"""Replay five material defect regressions against isolated defective implementations."""
from datetime import date
from hashlib import sha256
import json
import os
import subprocess
import sys
from provisions.model import HERE

ROOT=HERE.parent
CASES=[
 ('drop-exclusion','test_schedule4_clause2_exclusion',"['736580:?'] != ['736664:?']",'2017-09-08','2017-12-01'),
 ('allow-heading','test_heading_does_not_fall_into_remainder',"['729755:?', '736298:?'] != ['?', '?']",'heading treated as remainder','unknown'),
 ('composite-division','test_literal_divisions',str(date(2000,7,1).toordinal()),'literal Division 1 missed by invented composite alias','source-specific early dates'),
 ('ignore-boundary','test_truncated_original_block_withheld','is not None','date returned from a truncated source block','unknown'),
 ('repo-temp-cache','test_fresh_checkout_without_cache_directory','fresh checkout requires missing .cache directory',
  'Coal query and isolated rule run fail when the repository cache directory is absent',
  'both runs succeed using system temporary directories'),
]

def run():
    outcomes=[]
    for mode,test,marker,observed,expected in CASES:
        command=[sys.executable,'-m','unittest','provisions.test_check.ProvisionTests.'+test,'-v']
        env=os.environ.copy();env['PROVISIONS_MUTANT']=mode
        red=subprocess.run(command,cwd=ROOT,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        assert red.returncode==1 and 'FAIL: '+test in red.stdout and marker in red.stdout,red.stdout
        env.pop('PROVISIONS_MUTANT')
        green=subprocess.run(command,cwd=ROOT,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        assert green.returncode==0 and '\nOK\n' in green.stdout,green.stdout
        outcomes.append({'test':test,'mutation':mode,'red_exit':red.returncode,'red_result':observed,'expected':expected,'green_exit':green.returncode})
    return {'cases':outcomes,'mutation_location':'isolated generated Lean, parser source or temporary-directory factory; checked source unchanged',
            'data_sha256':sha256((HERE/'data.json').read_bytes()).hexdigest(),
            'program_sha256':sha256((ROOT/'LexAustralis/ProvisionsData.lean').read_bytes()).hexdigest(),
            'model_sha256':sha256((ROOT/'LexAustralis/Provisions.lean').read_bytes()).hexdigest(),
            'runner_sha256':sha256((HERE/'check.py').read_bytes()).hexdigest(),
            'routes_sha256':sha256((HERE/'routes.py').read_bytes()).hexdigest(),
            'tests_sha256':sha256((HERE/'test_check.py').read_bytes()).hexdigest(),
            'harness_sha256':sha256((HERE/'defect.py').read_bytes()).hexdigest()}

if __name__=='__main__':
    result=run();pin=HERE/'regression.json'
    if '--record' in sys.argv:pin.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    assert json.loads(pin.read_text())==result,'defect receipt drift'
    print(json.dumps(result,indent=2,sort_keys=True))
