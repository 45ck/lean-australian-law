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
verify: test compare proofs research expanded extensions continuation replay docs-check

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

.PHONY: extensions objects rebuild-objects
extensions:
	lake build LexAustralis.Catalogue LexAustralis.Start
	lake env lean ObjectCheck.lean
	$(PYTHON) -m unittest starts.test_start whole.test_objects chronology.test_replay editions.test_check -v
	$(PYTHON) -m unittest discover -s statewide -v
	$(PYTHON) -m editions.check
	$(PYTHON) statewide/parliament.py
	$(PYTHON) statewide/unproclaimed.py
	$(PYTHON) statewide/prove.py
	$(PYTHON) -m chronology.interim
	$(PYTHON) -m starts.run
	$(PYTHON) -m unittest federal.test_federal starts.test_regression events.test_events -v
	$(PYTHON) -m unittest nsw_current.test_assents publication.test_days savings.test_check provenance.test_check repeals.test_check retrospective.test_check -v
	$(PYTHON) federal/verify.py
	$(PYTHON) -m nsw_current.assents
	$(PYTHON) -m publication.days
	$(PYTHON) -m events.titles
	$(PYTHON) -m events.reconcile
	$(PYTHON) -m events.bindings
	$(PYTHON) -m savings.check
	$(PYTHON) -m provenance.check
	$(PYTHON) -m repeals.check
	$(PYTHON) -m retrospective.check
objects:
	lake build LexAustralis.Library
	lake env $(PYTHON) -m whole.objects "$(BOOKS)" "$(BOOKS)/Volumes" "$(BOOKS)/objects"
JOBS ?= 1
rebuild-objects:
	lake build LexAustralis.Library
	$(PYTHON) -m whole.library "$(BOOKS)" --emit "$(BOOKS)/Volumes"
	lake env $(PYTHON) -m whole.compile "$(BOOKS)/Volumes" "$(BOOKS)/objects" --jobs "$(JOBS)"
	$(MAKE) objects BOOKS="$(BOOKS)"


.PHONY: archive-rules
archive-rules:
	$(PYTHON) -m starts.extract "$(BOOKS)"
	$(PYTHON) -m editions.check --books "$(BOOKS)"
	$(PYTHON) -m events.reconcile --books "$(BOOKS)"
	$(PYTHON) -m savings.check --books "$(BOOKS)"
	$(PYTHON) -m provenance.check --books "$(BOOKS)"
	$(PYTHON) -m repeals.check --books "$(BOOKS)"
	$(PYTHON) -m retrospective.check --books "$(BOOKS)"
	$(PYTHON) -m appointments.check --books "$(BOOKS)" --pdf-cache
	$(PYTHON) -m appointments.publications --books "$(BOOKS)" --pdf-cache
	$(PYTHON) -m provisions.check --books "$(BOOKS)" --captures

.PHONY: continuation current-sources current-objects
continuation:
	$(PYTHON) -m unittest nsw_inventory.test_catalogue appointments.test_check appointments.test_publications current.test_census current.test_acquire current.test_pending current_assets.test_assets provisions.test_check -v
	$(PYTHON) -m nsw_inventory.catalogue
	$(PYTHON) -m nsw_inventory.evidence
	$(PYTHON) -m nsw_inventory.red_green
	$(PYTHON) -m appointments.mutations
	$(PYTHON) -m appointments.check --lean
	$(PYTHON) -m appointments.publications --lean
	$(PYTHON) -m current.census
	$(PYTHON) -m current.additions
	$(PYTHON) -m current.pending
	$(PYTHON) -m current.acquire
	$(PYTHON) -m current.check
	$(PYTHON) -m current_assets.red_green
	$(PYTHON) -m provisions.check
	$(PYTHON) -m provisions.defect
current-sources:
	$(PYTHON) -m current.census --cache current/.cache
	$(PYTHON) -m current.additions --cache current/.cache
	$(PYTHON) -m current.pending --cache current/.cache
	$(PYTHON) -m current.acquire --cache current/.cache
current-objects:
	lake build LexAustralis.Library
	lake env lean ObjectCheck.lean
	lake env $(PYTHON) -m current.pack current/.cache current/.cache/lean --compile
	lake env $(PYTHON) -m current_assets.pack current/.cache current_assets/.cache/build --compile

.PHONY: docs-check figures
docs-check:
	$(PYTHON) docs/check.py
	$(PYTHON) docs/render_figures.py --check
	$(PYTHON) docs/examples.py
figures:
	$(PYTHON) docs/render_figures.py
