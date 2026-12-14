"""Test a retrospective validation against an independent completion model."""
from datetime import date
from itertools import product,zip_longest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,json,re,subprocess
from axiom_check import check
from whole.pack import require
from whole.library import index,read_entry

HERE=Path(__file__).resolve().parent
LEAN=HERE/"Coal.lean"
PIN=HERE/"results.json"
YESNO=(None,False,True)
CODES={None:"?",False:"N",True:"Y"}
DAYS=[date.fromisoformat(d).toordinal() for d in
      ("2001-12-30","2001-12-31","2002-01-01","2002-04-03","2002-04-04","2002-04-05")]


def all_values(*cells):
    outcomes={all(vals) for vals in product(*[(False,True) if x is None else (x,) for x in cells])}
    return outcomes.pop() if len(outcomes)==1 else None


def expected():
    _,deemed,start,_,assent,_=DAYS
    for i in range(8):
        yield str({1:assent,2:assent,3:deemed,4:deemed,5:deemed,6:assent}.get(i,"?"))
    for knowledge,day in product(DAYS[-3:],DAYS):
        for identified,otherwise_effective in product(YESNO,repeat=2):
            usable = knowledge>=assent and day>=deemed and identified and otherwise_effective
            yield str(start) if usable else "?"
        for past,cp,np,state,hyp in product(YESNO,repeat=5):
            f=all_values(knowledge>=assent,day<=knowledge,past,cp)
            n=all_values(state,past,np)
            yield "".join(CODES[x] for x in (f,n,hyp if f else None,hyp if n else None))
    for knowledge,review,day in product(DAYS[-3:],DAYS[-3:],DAYS):
        if review==knowledge:
            continue
        for past,cp,np,state,hyp in product(YESNO,repeat=5):
            f=all_values(knowledge>=assent,review>=assent,day<=min(knowledge,review),past,cp)
            n=all_values(state,past,np)
            yield "".join(CODES[x] for x in (f,n,hyp if f else None,hyp if n else None))


def run(source=LEAN):
    return subprocess.check_output(["lake","env","lean","--run",str(source)],cwd=HERE.parent,text=True)


def archive(folder):
    rows=index(folder)
    found={}
    with (folder/"books.dat").open("rb") as stream:
        for i,start,stop in [(765,"2  Commencement","5  Commonwealth records"),
              (3325,"2  Commencement","[Minister's second reading"),
              (32526,"1A Validation relating to commencement of Act","Part 2 Provisions consequent"),
              (32526,"dissolution date means","\n")]:
            raw=read_entry(stream,rows[i])
            position=raw.index(start)
            last=raw.index(stop,position)
            excerpt=raw[position:last]
            require(excerpt and raw.count(start)==1,"ambiguous boundary")
            found[str(i)+":"+str(position)]={"edition":rows[i]["id"],"chars":len(excerpt),
                "sha256":sha256(excerpt.encode()).hexdigest()}
    return found


def compare(output):
    for i,(obs,want) in enumerate(zip_longest(output.splitlines(),expected())):
        require(obs==want,f"row {i} differs: {obs} vs {want}")
    return len(output.splitlines())


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--books",type=Path)
    p.add_argument("--record",action="store_true")
    a=p.parse_args()
    require(a.books or not a.record,"source archive needed")
    out=run()
    names=["Coal."+s for s in re.findall(r"^theorem (\w+)",LEAN.read_text(),re.M)]
    with TemporaryDirectory() as d:
        file=Path(d)/"Audit.lean"
        file.write_text(LEAN.read_text()+"\n"+"".join("#print axioms "+s+"\n" for s in names))
        ax=check(subprocess.check_output(["lake","env","lean",str(file)],cwd=HERE.parent,text=True),names)
    result=dict(axioms=ax,rows=compare(out),lean=sha256(LEAN.read_bytes()).hexdigest(),
        answers=sha256(out.encode()).hexdigest(),sources=archive(a.books) if a.books else json.loads(PIN.read_bytes())["sources"])
    if a.record:
        PIN.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    require(result==json.loads(PIN.read_bytes()),"changed result")
    print(result["rows"],"validation outputs and",len(ax),"declarations checked")
