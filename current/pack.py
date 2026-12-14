"""Build and re-import every captured EPUB spine as an edition-bound Lean value."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import time
from tempfile import TemporaryDirectory
import zipfile

from current.acquire import read,filename
from whole.library import literal
from whole.pack import require,file_hash

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent


def source_parts(cache):
    acts,_=read()
    for title,item in sorted(acts.items()):
        for document in item['documents']:
            meta,content=document['metadata'],document['content']
            path=cache/filename(meta)
            require(file_hash(path)==content['sha256'],'EPUB source changed')
            with zipfile.ZipFile(path) as archive:
                for i,part in enumerate(content['spine']):
                    raw=archive.read(part['path'])
                    require(len(raw)==part['bytes'] and sha256(raw).hexdigest()==part['sha256'],'spine source changed')
                    key='federal_register_of_legislation:{}/epub/{}/{}/{}/{}'.format(
                        meta['registerId'],meta['uniqueTypeNumber'],meta['volumeNumber'],meta['rectificationVersionNumber'],i)
                    yield title,key,raw


def generate(cache,dest,budget=2*1024*1024):
    dest.mkdir(exist_ok=True,parents=True)
    sources=dest/'source'
    sources.mkdir(exist_ok=True)
    index=[]
    digest=sha256()
    size=0
    with (dest/'epubs.dat').open('wb') as sink:
        for title,key,raw in source_parts(cache):
            header=f'C P {key} {len(raw)}\n'.encode()
            index.append(dict(title=title,id=key,offset=size,bytes=len(raw),sha256=sha256(raw).hexdigest()))
            for b in (header,raw):
                sink.write(b);digest.update(b);size+=len(b)
    frame_hash=digest.hexdigest()
    namespace='CurrentLaw_'+frame_hash[:12]
    modules=[]
    lines=[]
    members=[]
    used=0
    def flush():
        if not lines:return
        name=f'Current{frame_hash[:12]}V{len(modules):04}'
        raw=('import LexAustralis.Library\nopen LexAustralis.Library\nnamespace '+namespace+'\n'+
             ''.join(lines)+'end '+namespace+'\n').encode()
        (sources/(name+'.lean')).write_bytes(raw)
        modules.append(dict(name=name,sha256=sha256(raw).hexdigest(),members=list(members)))
        lines.clear();members.clear()
    for row,(_,key,raw) in zip(index,source_parts(cache),strict=True):
        require(key==row['id'],'source order changed')
        if used and used+len(raw)>budget:
            flush();used=0
        declaration='d'+str(row['offset'])
        lines.append(f'def {declaration} : Document := ⟨⟨.cth, .primary, {literal(key)}⟩, {literal(raw.decode())}⟩\n')
        members.append(declaration)
        used+=len(raw)
    flush()
    meta=dict(namespace=namespace,modules=modules,index=index,archive_bytes=size,framed_sha256=frame_hash)
    (dest/'manifest.json').write_text(json.dumps(meta,sort_keys=True,indent=2)+'\n')
    return meta


def invoke(args,env):
    for attempt in range(4):
        result=subprocess.run(args,cwd=ROOT,env=env,capture_output=True)
        if result.returncode!=-9:
            return result
        print('Retrying killed Lean process',attempt+1,flush=True)
        time.sleep(attempt+1)
    raise RuntimeError('Lean process repeatedly killed by resource pressure')


def compile_import(dest,meta,resume=False):
    sources=dest/'source'
    built=dest/'built'
    built.mkdir(exist_ok=True)
    env=os.environ.copy()
    env['LEAN_PATH']=os.pathsep.join([str(ROOT/'.lake/build/lib/lean'),str(built.resolve())])
    total,output=0,sha256()
    objs=[]
    namespace=meta['namespace']
    by_name={'d'+str(row['offset']):row for row in meta['index']}
    for i,module in enumerate(meta['modules']):
        name=module['name']
        source=sources/(name+'.lean')
        require(file_hash(source)==module['sha256'],'generated source changed')
        target=built/(name+'.olean')
        if not resume or not target.exists():
            compiled=invoke(['lean','-j1','-R',str(sources),'-o',str(target),str(source)],env)
            require(compiled.returncode==0,'Lean compilation failed: '+(compiled.stderr+compiled.stdout).decode()[:2000])
        require(target.is_file() and target.stat().st_size>0,'object missing')
        with TemporaryDirectory() as tmp:
            plan=Path(tmp)/'modules.txt'
            plan.write_text(name+' '+' '.join(module['members'])+'\n')
            args=['lean','-j1','--run','ObjectCheck.lean',str(plan)]
            if i==0:
                # The old namespace must not resolve a new collection's declaration.
                bad=invoke(args,env)
                require(bad.returncode!=0 and b'wrong module for LocalLaw.' in bad.stderr+bad.stdout,
                        'namespace collision was not rejected')
            got=invoke(args+[namespace],env)
            require(got.returncode==0,'Lean import failed: '+(got.stderr+got.stdout).decode()[:2000])
            require(f'imported 1 {len(module["members"])}' in got.stderr.decode().splitlines(),'incomplete object import')
            first=by_name[module['members'][0]]
            last=by_name[module['members'][-1]]
            end=last['offset']+len(f'C P {last["id"]} {last["bytes"]}\n'.encode())+last['bytes']
            with (dest/'epubs.dat').open('rb') as archive:
                archive.seek(first['offset'])
                require(got.stdout==archive.read(end-first['offset']),
                        'compiled object differs from its pinned source frame')
            output.update(got.stdout);total+=len(got.stdout)
        objs.append(dict(name=name,bytes=target.stat().st_size,sha256=file_hash(target)))
        print('Built and imported',i+1,len(meta['modules']),len(module['members']),flush=True)
    require(total==meta['archive_bytes'] and output.hexdigest()==meta['framed_sha256'],'import altered source bytes')
    (dest/'objects.json').write_text(json.dumps(objs,indent=2)+'\n')
    return dict(modules=len(meta['modules']),definitions=len(meta['index']),bytes=total,
                framed_sha256=output.hexdigest(),namespace=namespace,
                wrong_namespace='rejected',source_manifest=sha256((dest/'manifest.json').read_bytes()).hexdigest(),
                lean=subprocess.check_output(['lean','--version'],text=True).strip())


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache',type=Path)
    p.add_argument('destination',type=Path)
    p.add_argument('--compile',action='store_true')
    p.add_argument('--record',action='store_true')
    p.add_argument('--resume',action='store_true',help='reuse objects only after complete byte-for-byte readback')
    a=p.parse_args()
    require(not a.record or a.compile,'compile before recording')
    meta=generate(a.cache.resolve(),a.destination.resolve())
    if a.compile:
        result=compile_import(a.destination.resolve(),meta,a.resume)
        pin=HERE/'packed.json'
        if a.record:pin.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
        require(result==json.loads(pin.read_bytes()),'compiled source receipt changed')
        print(json.dumps(result,indent=2))
    else:
        print(len(meta['index']),'spine texts',meta['archive_bytes'],'bytes')
