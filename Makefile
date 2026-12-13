PYTHON ?= python3
.PHONY: test proofs compare replay verify research inventory-replay checks
test:
	$(PYTHON) -m unittest discover -s nsw -v
	$(PYTHON) -m unittest discover -s tests -v
	$(PYTHON) -m unittest discover -s corpus -v
	$(PYTHON) mutations.py
proofs:
	lake build
	$(PYTHON) axiom_check.py
	$(PYTHON) crosscheck.py
compare:
	$(PYTHON) compare.py --check
replay:
	$(PYTHON) corpus/replay.py upstream/australia-lean
checks:
	$(PYTHON) -m unittest discover -s inventory -v
	$(PYTHON) -m unittest discover -s authority -v
	$(PYTHON) -m unittest discover -s research -v
	$(PYTHON) -m authority.benchmark --check
	$(PYTHON) -m authority.control
	$(PYTHON) -m research.control
research: checks
	lake build LexAustralis.Reasoning LexAustralis.Temporal
	$(PYTHON) -m research.check
inventory-replay:
	$(PYTHON) inventory/check.py
	$(PYTHON) inventory/ids.py
verify: test compare proofs research expanded replay

BOOKS ?= local/books
.PHONY: expanded archive
expanded:
	$(PYTHON) -m unittest discover -s register -v
	$(PYTHON) -m unittest dates.test_recover amendments.test_reconstruct whole.test_library whole.test_supplement whole.test_locate amendments.new_south_wales.test_replay -v
	$(PYTHON) -m dates.recover
	$(PYTHON) -m dates.test_recover
	$(PYTHON) -m amendments.control
	$(PYTHON) register/reconcile.py
	lake build LexAustralis.Transitions LexAustralis.Catalogue LexAustralis.Observations LexAustralis.Admission LexAustralis.Supplement LexAustralis.TextEdit
	lake env lean Books.lean
	lake env lean NSWSources.lean
	$(PYTHON) -m transitions.admission
	$(PYTHON) -m amendments.lean_check
	$(PYTHON) -m transitions.replay
	$(PYTHON) -m dates.census
archive:
	lake build LexAustralis.Catalogue
	$(PYTHON) -m whole.catalogue "$(BOOKS)"
	$(PYTHON) -m whole.library "$(BOOKS)" --kernel
