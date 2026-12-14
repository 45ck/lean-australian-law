"""Run named identity and authority tests against deliberately defective parser copies."""
from pathlib import Path
import io
import unittest

from appointments import check
from appointments.test_check import Appointments


def main():
    source=Path(check.__file__).read_text()
    original=check.parse
    changes=[
        ("test_exact_act_number", 'require(re.search(heading, compact, re.I) is not None, "Act heading identity")',
         'require(True, "Act heading identity")'),
        ("test_authority", 'p.hostname == "gazette.nsw.gov.au" and p.path == expected_path',
         'p.path == expected_path')]
    for name, before, after in changes:
        assert source.count(before)==1
        namespace={"__file__":check.__file__, "__name__":"appointments_mutant"}
        exec(compile(source.replace(before,after), check.__file__, "exec"),namespace)
        try:
            check.parse=namespace["parse"]
            out=io.StringIO()
            result=unittest.TextTestRunner(stream=out).run(Appointments(name))
            assert len(result.failures)==1 and not result.errors and "ValueError not raised" in out.getvalue(), out.getvalue()
            print(f"RED {name}: defect allowed invalid evidence; expected assertion failed")
        finally:
            check.parse=original
        result=unittest.TextTestRunner(stream=io.StringIO()).run(Appointments(name))
        assert result.wasSuccessful()
        print(f"GREEN {name}: fixed parser rejected invalid evidence")


if __name__ == "__main__":
    main()
