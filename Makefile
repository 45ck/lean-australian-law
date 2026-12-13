PYTHON ?= python3
.PHONY: test proofs compare replay verify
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
verify: test compare proofs replay
