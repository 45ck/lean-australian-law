# Technical figures

These figures use a white background, a restrained colour palette and vector text. Titles, captions and source links state each figure's scope. SVGs can be embedded in GitHub or edited in a vector editor. The PDF is a four-page figure pack for review and print.

**[Download the vector PDF](figures.pdf)** · [Figure descriptions](figures.json) · [Build manifest](build.json)

## Figure 1: Source, model and result

![Source capture and rule translation feed separate data and model checks before supported query results.](architecture.svg)

The C4 container view shows the implemented local applications and file stores. Source material and a formal interpretation enter through separate paths. The model contributor records the translation and its assumptions. Independent legal review of that translation remains outstanding.

[SVG](architecture.svg) · [Editable DOT](architecture.dot) · [Architecture explanation](../architecture.md)

## Figure 2: A checkable AI workflow

![A proposed AI application selects a supported query, runs a CLI, and preserves the exact result or gap in its explanation.](ai-use.svg)

The UML activity view describes a proposed integration. Solid teal nodes identify existing query capability. Dashed amber nodes identify application work still to build. Result labels remain specific to the selected command; the figure does not define a common API.

[SVG](ai-use.svg) · [Editable DOT](ai-use.dot) · [AI technical note](../ai.md)

## Figure 3: Effective time and information cutoff

![Nine recorded event-selector outputs vary with effective date and information cutoff.](two-clocks.svg)

The cells are actual outputs of `research.history.receipt` for `C2011A00129/Sch3-Pt1`. Each axis shows three consecutive days around the relevant boundary. The result is historical metadata only; application, exceptions and savings remain unresolved.

[SVG](two-clocks.svg) · [All nine query receipts](temporal-data.json) · [Editable renderer](../render_figures.py) · [Source ledger](../../research/changes.json)

## Figure 4: Missing evidence and disagreement

![Four states from independent support and opposition bits: neither, support only, opposition only, or both.](evidence-states.svg)

This is a schematic of the two-bit `Evidence` datatype in `LexAustralis/Reasoning.lean`. It is not a probability plot or a diagram of every CLI's output states. The court evaluator and the commencement models have their own contracts.

[SVG](evidence-states.svg) · [Editable renderer](../render_figures.py) · [Lean datatype](../../LexAustralis/Reasoning.lean)

## Rebuild and inspect

The default documentation check uses Python's standard library. Regeneration also needs Graphviz's `dot` executable, matplotlib and PyMuPDF. The exact renderer versions used for the committed exports appear in [build.json](build.json). A different renderer may change the exported bytes even when the figure's meaning is unchanged.

From the repository root:

```sh
python3 docs/render_figures.py
python3 docs/render_figures.py --check
```

The renderer writes four SVGs, the vector PDF, the temporal query data and a manifest of source/output SHA-256 values. Temporary page PDFs belong in the ignored `.cache` directory. The check rejects changed inputs, changed exports, missing scalable SVG metadata and active or external SVG content. It does not automatically assess layout or legal correctness.

Inspect all SVGs at README width and all PDF pages after regeneration. Keep text legible, captions inside the page and the distinction between implemented and proposed work visible. No source image, active script or external font download is needed to view these figures.
