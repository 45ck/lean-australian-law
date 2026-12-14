"""Regression tests for legally material selector and provenance boundaries."""
from copy import deepcopy
from datetime import date
from pathlib import Path
from contextlib import ExitStack
from tempfile import TemporaryDirectory
import os
import unittest
from unittest.mock import patch
from provisions.model import environment, load, oracle, render
from provisions.check import execute, fixtures, validate

class ProvisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=load();cls.ids={p['id']:i for i,p in enumerate(cls.data['profiles'])}

    def test_schedule4_clause2_exclusion(self):
        """A user must receive 1 December, not 8 September, for this excluded clause."""
        i=self.ids['act-2017-010'];f=environment(domain='schedule',schedule='4',clause='2')
        got=execute([(i,True,None,f)],self.data,mutant=os.getenv('PROVISIONS_MUTANT')=='drop-exclusion')
        self.assertEqual(got,[str(date(2017,12,1).toordinal())+':?'])

    def test_original_provenance_required(self):
        i=self.ids['act-2010-042'];f=environment(domain='body',section='3')
        self.assertEqual(execute([(i,o,None,f) for o in [None,False]]),['?','?'])

    def test_unknown_clause_withheld(self):
        i=self.ids['act-2017-010'];f=environment(domain='schedule',schedule='4')
        self.assertEqual(execute([(i,True,None,f)]),['?'])

    def test_never_commenced_original_subsection(self):
        i=self.ids['act-1999-041'];f=environment(domain='body',part='3.4',section='61',subsection='6')
        self.assertEqual(execute([(i,True,None,f)]),['?'])

    def test_repeal_extent_required(self):
        i=self.ids['act-1998-133'];f=environment(domain='body',part='8',section='73')
        self.assertEqual(execute([(i,True,None,f)]),['?'])

    def test_boundary_fixtures(self):
        cases=fixtures(self.data)
        actual=execute([(i,True,None,f) for i,f,_ in cases])
        expected=['?' if d is None else str(date.fromisoformat(d).toordinal())+':?' for _,_,d in cases]
        self.assertEqual(actual,expected)

    def test_day_boundary(self):
        i=self.ids['act-2017-010'];f=environment(domain='schedule',schedule='4',clause='2')
        d=date(2017,12,1).toordinal()
        self.assertEqual(execute([(i,True,q,f) for q in (d-1,d,d+1)]),[f'{d}:0',f'{d}:1',f'{d}:1'])

    def test_conflicting_evidence_withheld(self):
        p=deepcopy(self.data['profiles'][0]);p['rules'].append(deepcopy(p['rules'][0]));p['rules'][-1]['day']='2018-01-02'
        f=environment(domain='body',section='3')
        self.assertIsNone(oracle(p,f,True))
        altered=deepcopy(self.data);altered['profiles'][0]=p
        self.assertEqual(execute([(0,True,None,f)],altered),['?'])

    def test_fresh_checkout_without_cache_directory(self):
        """Coal queries and isolated rule runs must work without a repository cache."""
        from provisions import check as runner, routes
        i=self.ids['act-2017-010'];f=environment(domain='schedule',schedule='4',clause='2')
        altered=deepcopy(self.data);altered['profiles'][i]['note']+=' [isolated execution]'
        with TemporaryDirectory() as folder, ExitStack() as stack:
            empty=Path(folder)
            (empty/'Check.lean').write_text((Path(__file__).parent/'Check.lean').read_text())
            self.assertFalse((empty/'.cache').exists())
            stack.enter_context(patch.object(runner,'HERE',empty))
            stack.enter_context(patch.object(routes,'HERE',empty))
            if os.getenv('PROVISIONS_MUTANT')=='repo-temp-cache':
                def legacy_temp(*args,**kwargs):
                    kwargs['dir']=empty/'.cache'
                    return TemporaryDirectory(*args,**kwargs)
                stack.enter_context(patch.object(runner,'TemporaryDirectory',legacy_temp))
                stack.enter_context(patch.object(routes,'TemporaryDirectory',legacy_temp))
            cases=[
                ('Coal query',lambda:routes.coal(date(2002,4,4).toordinal(),date(2002,1,1).toordinal(),True,True),
                 {'candidate_day':'2002-01-01','commonwealth_scope':None,'nsw_scope':None}),
                ('isolated rule run',lambda:execute([(i,True,None,f)],altered),
                 [str(date(2017,12,1).toordinal())+':?'])]
            for label,call,expected in cases:
                with self.subTest(component=label):
                    try:actual=call()
                    except FileNotFoundError as error:
                        if '.cache' not in Path(error.filename or '').parts:raise
                        self.fail('fresh checkout requires missing .cache directory: '+str(error))
                    self.assertEqual(actual,expected)
            self.assertFalse((empty/'.cache').exists())

    def test_data_join_and_reject_changed_ordinal(self):
        self.assertEqual(validate(self.data)['profiles'],len(self.data['profiles']))
        bad=deepcopy(self.data);bad['profiles'][0]['ordinal']=-1
        with self.assertRaises(AssertionError):validate(bad)

    def test_heading_does_not_fall_into_remainder(self):
        cases=[(self.ids['act-1998-017'],True,None,environment(domain='heading',part='4')),
               (self.ids['act-2015-050'],True,None,environment(domain='heading',part='11'))]
        mode='allow-heading' if os.getenv('PROVISIONS_MUTANT')=='allow-heading' else False
        self.assertEqual(execute(cases,self.data,mutant=mode),['?','?'])

    def test_literal_divisions(self):
        cases=[(self.ids['act-1998-133'],True,None,environment(domain='body',part='4',division='1',section='34')),
               (self.ids['act-1991-053'],True,None,environment(domain='body',part='5',division='1',section='12'))]
        mode='composite-division' if os.getenv('PROVISIONS_MUTANT')=='composite-division' else False
        self.assertEqual(execute(cases,self.data,mutant=mode),[str(date(1999,2,1).toordinal())+':?',str(date(1991,12,13).toordinal())+':?'])

    def test_truncated_original_block_withheld(self):
        from provisions.ingest import uniform_date
        prefix='Original legislation\nExample Act 2000 No 1\nDate of commencement, 1.1.2001, sec 2.\n'
        suffix='Date of commencement of section 4, 1.2.2001, sec 2.\nAmending legislation'
        parser=uniform_date
        if os.getenv('PROVISIONS_MUTANT')=='ignore-boundary':
            source=(Path(__file__).parent/'ingest.py').read_text()
            source=source.replace("    if start<0 or stop<0 or stop<=start:return None", "    if start<0:return None\n    if stop<0:stop=len(text)")
            scope={};exec(compile(source,'isolated_truncated_parser','exec'),scope)
            parser=scope['uniform_date']
        self.assertIsNone(parser(prefix,'act-2000-001'))
        self.assertIsNone(parser(prefix+suffix,'act-2000-001'))
        self.assertEqual(uniform_date(prefix+'Amending legislation','act-2000-001')['day'],'2001-01-01')

    def test_bad_field_name_rejected(self):
        with self.assertRaises(ValueError):environment(provison='3')

if __name__=='__main__':unittest.main()
