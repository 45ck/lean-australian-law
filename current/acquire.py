"""Fetch registered current Act editions whose register IDs are absent from the archive.

Keep every spine document byte-for-byte as UTF-8 XHTML. Assets have separate
digests. This is a source representation, not executable statutory meaning.
"""
import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from email.utils import parsedate_to_datetime
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
import time
from urllib.parse import unquote
import xml.etree.ElementTree as ET
import zipfile

from current.census import FIELDS, assessment, validate, read as census
from events.source import Collector, request, batches
from events.titles import read as titles
from starts.run import load
from whole.pack import require

HERE=Path(__file__).resolve().parent
DOCFIELDS=('registerId','titleId','format','extension','volumeNumber','uniqueTypeNumber',
           'rectificationVersionNumber','rectified','start','retrospectiveStart','sizeInBytes')


def selection():
    from current.additions import read as additions
    lists,_=titles()
    rows,_=census()
    acts=set(lists['Act'])
    acts.update(row['id'] for row in additions()['rows'] if row['collection']=='Act')
    existing={k.split(':')[1] for k in load()[2] if k.startswith('federal')}
    return sorted(row['titleId'] for row in rows if row['titleId'] in acts
                  and assessment(row,existing)=='register_id_absent')


def metadata(reader):
    selected=selection()
    selected_set=set(selected)
    expected={r['titleId']:r for r in census()[0] if r['titleId'] in selected_set}
    versions={}
    for i,group in enumerate(batches(selected)):
        where='titleId in ('+','.join("'"+x+"'" for x in group)+') and isCurrent eq true'
        url=request('Versions',filter=where,select=','.join(FIELDS)+',name',top=500,count='true')
        data=reader.read('act_versions_'+sha256(url.encode()).hexdigest()[:20],url)
        require('@odata.nextLink' not in data and len(data['value'])==data['@odata.count'], 'incomplete versions')
        for row in data['value']:
            require(row['titleId'] in group and row['titleId'] not in versions,'wrong or duplicate Act')
            validate({k:v for k,v in row.items() if k!='name'})
            require({k:row[k] for k in FIELDS}==expected[row['titleId']],
                    'current Act version changed between census and acquisition')
            require(assessment(row,set())=='register_id_absent','current edition unavailable or incomplete')
            versions[row['titleId']]=row
    require(sorted(versions)==selected,'missing Act versions')
    by_register={r['registerId']:r for r in versions.values()}
    require(len(by_register)==len(versions),'shared edition identity')
    documents=defaultdict(list)
    for i,group in enumerate(batches(sorted(by_register))):
        where='registerId in ('+','.join("'"+x+"'" for x in group)+") and type eq 'Primary' and format eq 'Epub'"
        url=request('Documents',filter=where,select=','.join(DOCFIELDS),top=500,count='true')
        data=reader.read('act_documents_'+sha256(url.encode()).hexdigest()[:20],url)
        require('@odata.nextLink' not in data and len(data['value'])==data['@odata.count'],'incomplete documents')
        for row in data['value']:
            require(set(row)==set(DOCFIELDS),'document schema changed')
            version=by_register.get(row['registerId'])
            require(version and row['titleId']==version['titleId'] and
                    row['start']==version['start'] and row['retrospectiveStart']==version['retrospectiveStart'],
                    'document belongs to another edition')
            require(row['format']=='Epub' and row['extension']=='.epub','wrong format')
            for field in ('volumeNumber','uniqueTypeNumber','rectificationVersionNumber','sizeInBytes'):
                require(type(row[field]) is int and row[field]>=0,'bad document number')
            require(0<row['sizeInBytes']<=64*1024*1024,'document size outside bound')
            documents[row['titleId']].append(row)
    require(sorted(documents)==selected,'one or more Acts have no EPUB')
    result={}
    for key,rows in documents.items():
        # A newer rectification can replace the original file at the same version.
        pairs=defaultdict(list)
        for row in rows: pairs[(row['uniqueTypeNumber'],row['volumeNumber'])].append(row)
        chosen=[]
        for pair,candidates in sorted(pairs.items()):
            high=max(r['rectificationVersionNumber'] for r in candidates)
            final=[r for r in candidates if r['rectificationVersionNumber']==high]
            require(len(final)==1,'ambiguous rectification')
            chosen.extend(final)
        for unique in {r['uniqueTypeNumber'] for r in chosen}:
            volumes=sorted(r['volumeNumber'] for r in chosen if r['uniqueTypeNumber']==unique)
            require(volumes==[0] or volumes==list(range(1,max(volumes)+1)),'missing volume')
        result[key]=dict(version=versions[key],documents=chosen)
    return result


def member_name(base,href):
    require(not re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:',href) and not href.startswith('/'),'external EPUB member')
    name=posixpath.normpath(posixpath.join(base,unquote(href.split('#')[0])))
    require(not name.startswith('../') and name not in ('','..','.'),'escaping EPUB member')
    return name


def epub(path):
    with zipfile.ZipFile(path) as archive:
        names=archive.namelist()
        require(len(names)==len(set(names)),'duplicate ZIP member')
        require(sum(i.file_size for i in archive.infolist())<=256*1024*1024,'oversized EPUB expansion')
        require(archive.read('mimetype').strip()==b'application/epub+zip','wrong container type')
        container=ET.fromstring(archive.read('META-INF/container.xml'))
        roots=container.findall('.//{urn:oasis:names:tc:opendocument:xmlns:container}rootfile')
        require(len(roots)==1,'ambiguous EPUB package')
        opf=member_name('',roots[0].attrib['full-path'])
        root=ET.fromstring(archive.read(opf))
        ns={'p':'http://www.idpf.org/2007/opf'}
        items=root.findall('./p:manifest/p:item',ns)
        manifest={r.attrib['id']:r.attrib for r in items}
        require(len(manifest)==len(items),'duplicate manifest ID')
        refs=root.findall('./p:spine/p:itemref',ns)
        require(refs,'empty EPUB spine')
        spine=[]
        seen=set()
        for ref in refs:
            item=manifest[ref.attrib['idref']]
            require(item['media-type']=='application/xhtml+xml','non-XHTML spine content')
            name=member_name(posixpath.dirname(opf),item['href'])
            require(name not in seen,'repeated spine document')
            seen.add(name)
            raw=archive.read(name)
            text=raw.decode('utf-8')
            require(text and text.encode()==raw,'noncanonical UTF-8')
            spine.append(dict(path=name,bytes=len(raw),sha256=sha256(raw).hexdigest()))
        declared={member_name(posixpath.dirname(opf),r['href']) for r in manifest.values()}
        require(declared<=set(names),'missing asset')
        html={member_name(posixpath.dirname(opf),r['href']) for r in manifest.values()
              if r['media-type']=='application/xhtml+xml'}
        require(seen==html,'XHTML content outside the checked spine')
        actual_html={n for n in names if n.lower().endswith(('.html','.xhtml','.htm'))}
        require(actual_html<=html,'HTML file omitted from the manifest')
        members=[]
        for name in sorted(names):
            require(member_name('',name)==name,'unsafe ZIP name')
            raw=archive.read(name)
            members.append(dict(path=name,bytes=len(raw),sha256=sha256(raw).hexdigest()))
        images=[member_name(posixpath.dirname(opf),r['href']) for r in manifest.values()
                if r['media-type'].startswith('image/')]
        return dict(package=opf,spine=spine,members=members,images=sorted(images))


def filename(row):
    return '{}_{}_{}_{}.epub'.format(row['registerId'],row['uniqueTypeNumber'],
        row['volumeNumber'],row['rectificationVersionNumber'])


def source_url(row):
    return ("https://api.prod.legislation.gov.au/v1/documents/find(registerId='{}',type='Primary',"
            "format='Epub',uniqueTypeNumber={},volumeNumber={},rectificationVersionNumber={})").format(
                row['registerId'],row['uniqueTypeNumber'],row['volumeNumber'],row['rectificationVersionNumber'])


def download(row,cache,fetch):
    path=cache/filename(row)
    headers=path.with_suffix('.headers')
    url=source_url(row)
    if fetch and not path.exists():
        temp=path.with_suffix('.part')
        time.sleep(1)
        subprocess.run(['curl','--proto','=https','-fsS','--retry','2','--retry-delay','3',
            '--max-time','60','--max-filesize',str(row['sizeInBytes']),'-D',str(headers),
            url,'-o',str(temp)],check=True)
        require(temp.stat().st_size==row['sizeInBytes'],'download length differs')
        epub(temp)
        temp.replace(path)
    raw=path.read_bytes()
    require(len(raw)==row['sizeInBytes'],'cached length differs')
    times=[s[5:].strip() for s in headers.read_text().splitlines() if s.lower().startswith('date:')]
    require(times,'missing HTTP date')
    return dict(url=url,when=parsedate_to_datetime(times[-1]).isoformat(),bytes=len(raw),
                sha256=sha256(raw).hexdigest(),**epub(path))


def capture(cache,fetch,record):
    reader=Collector(cache,fetch)
    all_acts=metadata(reader)
    result={}
    def one(pair):
        key,item=pair
        output=dict(version=item['version'],documents=[])
        for doc in item['documents']:
            output['documents'].append(dict(metadata=doc,content=download(doc,cache,fetch)))
        return key,output
    with ThreadPoolExecutor(max_workers=3) as pool:
        for key,output in pool.map(one,sorted(all_acts.items())):
            raw=(json.dumps(output,sort_keys=True,indent=2)+'\n').encode()
            dest=HERE/'acts'/(key+'.json')
            if record:
                dest.parent.mkdir(exist_ok=True)
                dest.write_bytes(raw)
            require(dest.read_bytes()==raw,'captured source changed '+key)
            result[key+'.json']=sha256(raw).hexdigest()
            print('Captured',key,sum(x['content']['bytes'] for x in output['documents']),flush=True)
    meta=dict(selection=selection(),sources=reader.receipts,files=result)
    pin=HERE/'capture.json'
    if record:pin.write_text(json.dumps(meta,sort_keys=True,indent=2)+'\n')
    require(json.loads(pin.read_bytes())==meta,'changed capture manifest')
    return read()


def read():
    pin=json.loads((HERE/'capture.json').read_bytes())
    require(pin['selection']==selection(),'selection changed')
    acts={}
    for name,digest in pin['files'].items():
        raw=(HERE/'acts'/name).read_bytes()
        require(sha256(raw).hexdigest()==digest,'Act receipt changed')
        item=json.loads(raw)
        require(item['version']['titleId']+'.json'==name,'Act identity changed')
        acts[item['version']['titleId']]=item
    require(sorted(acts)==pin['selection'],'missing Act receipt')
    return acts,pin


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path)
    p.add_argument('--fetch',action='store_true')
    p.add_argument('--record',action='store_true')
    a=p.parse_args()
    require(a.cache or not(a.fetch or a.record),'cache required')
    acts,pin=capture(a.cache,a.fetch,a.record) if a.cache else read()
    docs=[d['content']for a in acts.values()for d in a['documents']]
    print(dict(Acts=len(acts),EPUBs=len(docs),spine_files=sum(len(d['spine'])for d in docs),
               image_assets=sum(len(d['images'])for d in docs)))
