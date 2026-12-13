"""Reconcile every committed parliamentary label and run the Lean proof audit."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

from parliament import HERE, require, digest
sys.path.insert(0, str(HERE.parent))
from axiom_check import check


def oracle():
    for source in ("instruments","unproclaimed"):
        data = (HERE/(source+".tsv")).read_bytes()
        pin = json.loads((HERE/(source+".json")).read_bytes())
        require(digest(data) == pin.get("row_sha256",pin.get("sha256")),"ledger drift")
        header,*rows = data.decode().splitlines()
        if source=="instruments":
            for line in rows:
                uid,_,_,a,_,b = line.split("\t")
                yield uid+"\t"+"-ACB"[(a=="D")+2*(b=="D")]
        else:
            days = header.split("\t")[2:]
            require("2026-12-14" not in days,"choose another negative control")
            for line in rows:
                title,_,*cells = line.split("\t")
                for key,obs in zip(days,cells,strict=True):
                    yield "\t".join([title,key,obs[0]])
                yield title+"\t2026-12-14\t*"


def run(record=False):
    names = re.findall(r"^#print axioms (\S+)$",(HERE/"Signals.lean").read_text(),re.M)
    stream = subprocess.check_output(["lake","env","lean","--run","statewide/Signals.lean"],
                                     cwd=HERE.parent,text=True)
    ax = check(stream,names)
    results = [s for s in stream.splitlines() if "\t" in s]
    require(results==list(oracle()),"signal disagreement")
    result = dict(rows=len(results), axioms=ax, outputs_sha256=digest(("\n".join(results)+"\n").encode()))
    path = HERE/"proof.json"
    if record:
        path.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    require(result==json.loads(path.read_bytes()),"evidence drift")
    print(len(ax),"declarations checked,",len(results),"parliamentary outputs agreed")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    run(parser.parse_args().record)
