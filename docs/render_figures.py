"""Render editable technical figures and bind each export to its source inputs.

Rendering needs Graphviz, matplotlib and PyMuPDF. --check uses only the standard
library. Figures describe the repository; they do not add legal evidence.
"""
import argparse
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "docs" / "figures"
SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read():
    return json.loads((HERE / "figures.json").read_bytes())


def bind_svg(raw, spec):
    root = ET.fromstring(raw)
    for item in list(root):
        if item.tag in (f"{{{SVG}}}title", f"{{{SVG}}}desc", f"{{{SVG}}}metadata"):
            root.remove(item)
    title = ET.Element(f"{{{SVG}}}title", id=spec["id"] + "-title")
    title.text = spec["title"]
    desc = ET.Element(f"{{{SVG}}}desc", id=spec["id"] + "-desc")
    desc.text = spec["description"]
    root.insert(0, title)
    root.insert(1, desc)
    root.set("role", "img")
    root.set("aria-labelledby", title.attrib["id"] + " " + desc.attrib["id"])
    if not root.get("viewBox"):
        raise ValueError("SVG lacks a scalable viewBox")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"


def temporal_data():
    sys.path.insert(0, str(ROOT))
    from research.history import load, receipt
    data = load()
    key = "C2011A00129/Sch3-Pt1"
    events = [event for event in data["events"] if event["key"] == key]
    if len(events) != 1 or events[0]["kind"] != "commence":
        raise ValueError("Temporal figure requires one recorded commencement event")
    event = events[0]
    effective = [(date.fromisoformat(event["effective"]) + timedelta(days=n)).isoformat() for n in (-1, 0, 1)]
    known = [(date.fromisoformat(event["known"]) + timedelta(days=n)).isoformat() for n in (-1, 0, 1)]
    rows = [receipt(data, key, day, cutoff) for cutoff in known for day in effective]
    permitted = {"no_visible_event", "commencement_recorded"}
    if any(row["state"] not in permitted for row in rows):
        raise ValueError("Temporal figure requires review: result vocabulary changed")
    return dict(key=key, effective=effective, known=known, queries=rows,
                scope="Historical event metadata; application and savings unresolved.")


def plots(cache, specs):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    matplotlib.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13,
                               "svg.fonttype": "none", "svg.hashsalt": "lean-australian-law",
                               "pdf.fonttype": 42, "axes.unicode_minus": False})
    ink, muted, teal, light, grey = "#172B3A", "#465766", "#176B69", "#EAF4F3", "#F1F4F7"

    def save(fig, name):
        svg = cache / (name + ".svg")
        fig.savefig(svg, format="svg", metadata={"Date": None, "Creator": "Lean Australian Law"})
        fig.savefig(cache / (name + ".pdf"), format="pdf",
                    metadata={"CreationDate": None, "ModDate": None, "Creator": "Lean Australian Law"})
        (HERE / (name + ".svg")).write_bytes(bind_svg(svg.read_bytes(), specs[name]))
        plt.close(fig)

    data = temporal_data()
    def date_label(day):
        value = date.fromisoformat(day)
        return f"{value.day} {value:%b %Y}"
    (HERE / "temporal-data.json").write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    fig, ax = plt.subplots(figsize=(10.4, 6.7))
    fig.subplots_adjust(left=.23, right=.96, top=.77, bottom=.23)
    fig.text(.06, .94, "03  TWO DATES, TWO DIFFERENT QUESTIONS", weight="bold", size=17, color=ink)
    fig.text(.06, .885, "Nine actual queries · C2011A00129 / Schedule 3 Part 1", size=12, color=muted)
    for index, row in enumerate(data["queries"]):
        x, y = index % 3, index // 3
        visible = row["state"] == "commencement_recorded"
        ax.add_patch(Rectangle((x - .5, y - .5), 1, 1,
                              facecolor=light if visible else grey, edgecolor="white", linewidth=4))
        label = "Recorded start\n" + date_label(row["event"]["effective"]) if visible else "No visible\nevent"
        ax.text(x, y, label, ha="center", va="center", size=12.5, color=teal if visible else muted)
    ax.set(xlim=(-.5, 2.5), ylim=(2.5, -.5))
    ax.set_xticks(range(3), [date_label(day) for day in data["effective"]])
    ax.set_yticks(range(3), [date_label(day) for day in data["known"]])
    ax.set_xlabel("Effective date in the query", labelpad=15, color=ink)
    ax.set_ylabel("Information cutoff", labelpad=18, color=ink)
    ax.tick_params(length=0, pad=10, labelsize=12, colors=muted)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.text(.06, .09, "A later recorded rule can describe an earlier effect. The cutoff controls which evidence is visible.", size=11, color=muted)
    fig.text(.06, .045, "This plot reports the event selector. It does not establish application, exceptions or savings.", size=11, color=muted)
    save(fig, "two-clocks")

    fig, ax = plt.subplots(figsize=(10.4, 6.7))
    fig.subplots_adjust(left=.25, right=.94, top=.78, bottom=.23)
    fig.text(.06, .94, "04  MISSING EVIDENCE ≠ DISAGREEMENT", weight="bold", size=17, color=ink)
    fig.text(.06, .885, "The implemented Evidence type stores support and opposition independently", size=12, color=muted)
    values = [
        (0, 0, "Neither recorded", "pos = false · neg = false", grey, muted),
        (1, 0, "Support only", "pos = true · neg = false", light, teal),
        (0, 1, "Opposition only", "pos = false · neg = true", "#FFF4E9", "#864221"),
        (1, 1, "Both recorded", "pos = true · neg = true", "#F7ECEE", "#8F3F4B"),
    ]
    for x, y, title, detail, color, foreground in values:
        ax.add_patch(Rectangle((x - .5, y - .5), 1, 1, facecolor=color, edgecolor="white", linewidth=5))
        ax.text(x, y - .08, title, ha="center", va="center", size=16, weight="bold", color=foreground)
        ax.text(x, y + .13, detail, ha="center", va="center", size=11.5, color=foreground)
    ax.set(xlim=(-.5, 1.5), ylim=(1.5, -.5))
    ax.set_xticks([0, 1], ["Absent", "Present"])
    ax.set_yticks([0, 1], ["Absent", "Present"])
    ax.set_xlabel("Positive support", labelpad=15, color=ink)
    ax.set_ylabel("Negative support", labelpad=18, color=ink)
    ax.tick_params(length=0, pad=10, labelsize=12, colors=muted)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.text(.06, .09, "Datatype schematic from LexAustralis/Reasoning.lean. These cells are not probabilities.", size=11, color=muted)
    fig.text(.06, .045, "Court dispositions and the three-valued commencement models have separate output vocabularies.", size=11, color=muted)
    save(fig, "evidence-states")
    return matplotlib.__version__


def build():
    import fitz
    config = read()
    specs = {f["id"]: f for f in config["figures"]}
    cache = HERE / ".cache"
    cache.mkdir(exist_ok=True)
    graphviz = subprocess.check_output(["dot", "-V"], stderr=subprocess.STDOUT, text=True).strip()
    for spec in config["figures"]:
        if spec["source"].endswith(".dot"):
            source = HERE / spec["source"]
            svg = subprocess.check_output(["dot", "-Tsvg", str(source)])
            (HERE / (spec["id"] + ".svg")).write_bytes(bind_svg(svg, spec))
            subprocess.run(["dot", "-Tpdf", str(source), "-o", str(cache / (spec["id"] + ".pdf"))], check=True)
    matplotlib_version = plots(cache, specs)
    bundle = fitz.open()
    for index, spec in enumerate(config["figures"], 1):
        page = bundle.new_page(width=595.28, height=841.89)
        page.insert_text((40, 35), "LEAN AUSTRALIAN LAW  /  TECHNICAL FIGURES", fontsize=9, color=(.27, .34, .4))
        page.insert_text((40, 60), f"Figure {index}. {spec['title']}", fontsize=14, color=(.09, .17, .23))
        with fitz.open(cache / (spec["id"] + ".pdf")) as source:
            page.show_pdf_page(fitz.Rect(35, 85, 560, 675), source, 0, keep_proportion=True)
        remaining = page.insert_textbox(fitz.Rect(40, 700, 555, 802), spec["description"], fontsize=10.5,
                                       color=(.27, .34, .4), lineheight=1.4)
        if remaining < 0:
            raise ValueError("Figure caption does not fit")
        page.insert_text((40, 824), f"14 December 2026  |  Editable sources: docs/figures  |  {index}/4", fontsize=8)
    bundle.set_metadata({"title": "Lean Australian Law: technical figures", "author": "Lean Australian Law project",
                         "subject": "Implemented source and model checks; proposed AI integration and explicit boundaries"})
    bundle.save(HERE / "figures.pdf", garbage=4, deflate=True, no_new_id=True)
    bundle.close()
    inputs = {"docs/render_figures.py", "docs/figures/figures.json"}
    for spec in config["figures"]:
        inputs.update(spec["evidence"])
        inputs.add(str((HERE / spec["source"]).resolve().relative_to(ROOT)))
    outputs = [spec["id"] + ".svg" for spec in config["figures"]] + ["figures.pdf", "temporal-data.json"]
    receipt = dict(inputs={p: digest(ROOT / p) for p in sorted(inputs)},
                   outputs={p: digest(HERE / p) for p in outputs},
                   renderers=dict(graphviz=graphviz, matplotlib=matplotlib_version, pymupdf=fitz.VersionBind),
                   figures=len(config["figures"]), temporal_queries=9,
                   legal_validation="not performed by figure rendering")
    (HERE / "build.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    check()


def check():
    receipt = json.loads((HERE / "build.json").read_bytes())
    for name, expected in receipt["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("Figure input changed; rebuild and review: " + name)
    for name, expected in receipt["outputs"].items():
        if digest(HERE / name) != expected:
            raise ValueError("Figure output changed: " + name)
    for spec in read()["figures"]:
        root = ET.fromstring((HERE / (spec["id"] + ".svg")).read_bytes())
        if root.tag != f"{{{SVG}}}svg" or root.get("role") != "img" or not root.get("viewBox"):
            raise ValueError("Invalid SVG root")
        if root.find(f"{{{SVG}}}title").text != spec["title"] or root.find(f"{{{SVG}}}desc").text != spec["description"]:
            raise ValueError("SVG accessible description changed")
        for element in root.iter():
            if element.tag.split("}")[-1] in ("script", "foreignObject", "image"):
                raise ValueError("Unexpected active or raster content")
            if any(k.split("}")[-1] in ("href", "src") for k in element.attrib):
                raise ValueError("External or embedded dependency in standalone SVG")
    print("4 vector figures, 9 recorded temporal queries and all source/output hashes checked")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    check() if args.check else build()
