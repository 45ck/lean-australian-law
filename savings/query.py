"""Query the bounded historical NSW tenancy comparison in Lean."""
import argparse
from datetime import date
import json

from .check import run, SOURCE

BOOL = {'yes':'(some true)', 'no':'(some false)', '?':'none'}
TERMS = {'periodic':'.periodic','short':'.underTwoYears','long':'.atLeastTwoYears','?':'.unresolved'}
KEYS = {
    'notice': ['oldAct36_1','protection36_2','oldSection111'],
    'rent': ['amended41Route','saved42','separate34_3','saved42_1Bar'],
    'terms': ['section35Scope','petAmendmentScope','carriedConsent'],
}


def local_day(text):
    return date.fromisoformat(text).isoformat().replace('-','')


def optional_day(text):
    return 'none' if text == '?' else '(some '+local_day(text)+')'


def expression(args):
    args = vars(args)
    # Construct Lean terms from checked calendar dates and finite lookups only.
    name = args['name']
    day = local_day(args['as_of'])
    if name == 'rent':
        return ' '.join(['rent',day,optional_day(args['entered']),TERMS[args['term']],
                         BOOL[args['within_term']],BOOL[args['amount_or_method']]])
    if name == 'notice':
        return ' '.join(['notice',day,optional_day(args['given']),BOOL[args['under84to87']]])
    if name == 'terms':
        return ' '.join(['terms',day,BOOL[args['prior_consent']]])
    raise ValueError('unsupported question')


def decode(name, raw):
    result = json.loads(raw)
    if result == '-':
        return {'scope':'outside historical window or event after query day'}
    return dict(zip(KEYS[name], ({'0':False,'1':True,'?':None}[c] for c in result),strict=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='name',required=True)
    for key in KEYS:
        cmd = commands.add_parser(key)
        cmd.add_argument('as_of')
        if key == 'notice':
            cmd.add_argument('given')
            cmd.add_argument('under84to87',choices=BOOL)
        elif key == 'terms':
            cmd.add_argument('prior_consent',choices=BOOL)
        else:
            cmd.add_argument('entered')
            cmd.add_argument('term',choices=TERMS)
            cmd.add_argument('within_term',choices=BOOL)
            cmd.add_argument('amount_or_method',choices=BOOL)
    args = parser.parse_args()
    try:
        expr = expression(args)
    except ValueError as err:
        parser.error(str(err))
    code = SOURCE.read_text().split('def main : IO Unit')[0]
    result = run(code + 'open Tenancies\n#eval showRow (' + expr + ')\n')
    print(json.dumps(decode(args.name,result),indent=2))


if __name__ == '__main__':
    main()
