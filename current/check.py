"""Compare every observed edition assessment with Lean and reject known defects."""
import argparse
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from axiom_check import check as audit
from current import census
from current.test_census import CensusTests
from current.test_acquire import regressions as epub_regressions
from starts.run import load
from whole.pack import require

HERE=Path(__file__).resolve().parent
LEAN=HERE/'Edition.lean'


def bits(row, captured):
    values=(row['isCurrent'],row['status']=='InForce',row['registerId'] is not None,
            row['hasUnincorporatedAmendments'],row['isLatest'],row['registerId'] in captured)
    return sum(int(value)*(1 << (5-i)) for i,value in enumerate(values))


def oracle(n):
    # Each outcome is stated as a complete set of constraints, independently
    # of the production classifier's ordered conditionals.
    current,force,registered,pending,latest,captured=(bool(n & (1<<i)) for i in range(5,-1,-1))
    possible={
        'filter_conflict':not all((current,force)),
        'unregistered_current':all((current,force,not registered)),
        'unincorporated_amendments':all((current,force,registered,pending)),
        'current_not_latest':all((current,force,registered,not pending,not latest)),
        'register_id_present':all((current,force,registered,not pending,latest,captured)),
        'register_id_absent':all((current,force,registered,not pending,latest,not captured)),
    }
    answers=[k for k,v in possible.items() if v]
    require(len(answers)==1,'non-exclusive specification')
    return answers[0]


def regressions():
    from current import test_census
    original=test_census.assessment
    defects=[('test_existing_title_does_not_cover_new_compilation',
              lambda row,archived: 'register_id_present' if row['titleId'] in archived else original(row,archived)),
             ('test_pending_amendments_block_complete_text_claim',
              lambda row,archived: original(dict(row,hasUnincorporatedAmendments=False),archived)),
             ('test_latest_registered_is_not_necessarily_current',
              lambda row,archived: original(dict(row,isCurrent=True),archived))]
    log=[]
    for name,mutant in defects:
        with patch.object(test_census,'assessment',mutant):
            result=unittest.TextTestRunner(stream=StringIO()).run(unittest.TestSuite([CensusTests(name)]))
        require(len(result.failures)==1 and not result.errors,'defect escaped '+name)
        result2=unittest.TextTestRunner(stream=StringIO()).run(unittest.TestSuite([CensusTests(name)]))
        require(result2.wasSuccessful(),'fix failed '+name)
        log.append(dict(test=name,defect='assertion_failed',fixed='passed'))
    return log


def run():
    output=subprocess.check_output(['lake','env','lean','--run',str(LEAN)],cwd=HERE.parent,text=True)
    observed=output.splitlines()
    require(observed==[oracle(i) for i in range(64)],'Lean differs from finite specification')
    rows,meta=census.read()
    archived={k.split(':')[1] for k in load()[2] if k.startswith('federal')}
    counts={}
    for row in rows:
        answer=observed[bits(row,archived)]
        require(answer==census.assessment(row,archived),'source edition differs')
        counts[answer]=counts.get(answer,0)+1
    names=['CurrentEdition.'+x for x in re.findall(r'^theorem (\w+)',LEAN.read_text(),re.M)]
    with TemporaryDirectory() as folder:
        p=Path(folder)/'Audit.lean'
        p.write_text(LEAN.read_text()+'\n'+''.join('#print axioms '+n+'\n' for n in names))
        axioms=audit(subprocess.check_output(['lake','env','lean',str(p)],cwd=HERE.parent,text=True),names)
    return dict(lean=sha256(LEAN.read_bytes()).hexdigest(),axioms=axioms,finite_cases=64,
                observed_rows=len(rows),answers=sha256(output.encode()).hexdigest(),
                corpus=sha256((HERE/'census.json').read_bytes()).hexdigest(),
                assessments=counts,regressions=regressions()+[epub_regressions()])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    a=p.parse_args()
    result=run()
    pin=HERE/'checks.json'
    if a.record: pin.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    require(result==json.loads(pin.read_bytes()),'edition checks changed')
    print(json.dumps(result,indent=2))
