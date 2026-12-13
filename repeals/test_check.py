"""Fault probes for self-repeal dates and scope."""
from datetime import date
import os
from unittest import TestCase

from .extract import parse
from .check import entries, execute, LEAN, LEDGER, trial
from starts.run import catalogue


class RepealTests(TestCase):
    def test_lowercase_regulation_cannot_repeal_whole_title(self):
        # Two individual clauses in F2024C01027 matched the first wider grammar.
        line = '(2) This regulation is repealed at the end of 2 December 2024.'
        self.assertFalse(parse(line))
        self.assertNotIn('F2024C01027',LEDGER.read_text())

    def test_bare_day_remains_unresolved(self):
        d=date(2025,9,1)
        self.assertEqual(trial(1,'on',d,date(2024,1,1),d)[1],'1 - unknown')

    def test_guarded_or_invalid_date(self):
        s='This instrument is repealed at the start of 29 February 2024.'
        self.assertEqual(parse(s)[0][:2],('start','2024-02-29'))
        for bad in (s.replace('2024','2023'),s[:-1]+' unless revoked.', 'Only '+s):
            self.assertFalse(parse(bad))

    def test_reordered_edition(self):
        raw=LEDGER.read_bytes().splitlines(keepends=True)
        with self.assertRaisesRegex(ValueError,'edition binding'):
            list(entries(raw[1]+raw[0],catalogue()))

    def test_last_day_survives(self):
        code=LEAN.read_text()
        if os.environ.get('REPEAL_MUTANT')=='flip':
            code=code.replace('"end" => pure Edge.last','"end" => pure Edge.first')
        result=execute(['1 end 100 90 100','1 start 100 90 100'],code)
        self.assertEqual(result.splitlines(),['1 101 inside','1 100 later'])
