"""Confirm that failures of source and effect checking are each detected."""
from unittest.mock import patch
from amendments import reconstruct as r
from amendments.test_reconstruct import Reconstruction

if __name__ == "__main__":
    for name, target, fault in [
            ("test_wrong_edition", "load_bytes", lambda p, name, entry: (p / (name + ".html")).read_bytes()),
            ("test_damaged_patch", "transition", lambda before, kind, arg, expected: r.apply(before, kind, arg))]:
        with patch.object(r, target, fault):
            red = Reconstruction(name).run()
        if red.errors or len(red.failures) != 1 or "ValueError not raised" not in red.failures[0][1]:
            raise RuntimeError("wrong failure or surviving defect", name)
        if not Reconstruction(name).run().wasSuccessful():
            raise RuntimeError("regression", name)
        print(name, "failed on omitted check and passed on original")
