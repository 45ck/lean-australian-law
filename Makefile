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
verify: test compare proofs research replay
