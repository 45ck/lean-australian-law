"""Check local documentation destinations and GitHub-style heading anchors.

External URLs are not fetched. This validates repository navigation, not source
authority, legal claims, remote availability or accessibility conformance.
"""
from collections import Counter
import html
import os
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {".git", ".lake", ".cache", "upstream", "local", "review", "__pycache__"}
LINK = re.compile(r"(!?)\[([^\]\n]*)\]\(([^)\n]+)\)")


def markdown():
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [name for name in dirs if name not in EXCLUDED]
        for name in sorted(files):
            if name.endswith(".md"):
                yield Path(folder) / name


def prose(text):
    result, fence = [], None
    for line in text.splitlines():
        match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if match:
            marker = match[1][0]
            if fence is None:
                fence = marker
            elif fence == marker:
                fence = None
            result.append("")
        else:
            result.append(line if fence is None else "")
    return result


def anchors(path):
    counts, found = Counter(), set()
    for line in prose(path.read_text()):
        heading = re.match(r"^#{1,6}\s+(.+?)(?:\s+#+)?$", line)
        if not heading:
            continue
        title = html.unescape(heading[1])
        title = re.sub(r"!?\[([^]]+)\]\([^)]*\)", r"\1", title)
        title = re.sub(r"<[^>]+>", "", title)
        slug = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
        suffix = counts[slug]
        counts[slug] += 1
        found.add(slug + (f"-{suffix}" if suffix else ""))
    return found


def check():
    files = list(markdown())
    errors, links, images, cached_anchors = [], 0, 0, {}
    for source in files:
        for number, line in enumerate(prose(source.read_text()), 1):
            for is_image, label, destination in LINK.findall(line):
                destination = destination.strip().strip("<>")
                uri = urlsplit(destination)
                if uri.scheme or uri.netloc:
                    continue
                links += 1
                if is_image:
                    images += 1
                    if not label.strip():
                        errors.append(f"{source.relative_to(ROOT)}:{number}: missing image description")
                target = (source.parent / unquote(uri.path)).resolve() if uri.path else source
                if not target.exists():
                    errors.append(f"{source.relative_to(ROOT)}:{number}: missing {destination}")
                    continue
                if uri.fragment and target.suffix == ".md":
                    if target not in cached_anchors:
                        cached_anchors[target] = anchors(target)
                    if unquote(uri.fragment) not in cached_anchors[target]:
                        errors.append(f"{source.relative_to(ROOT)}:{number}: missing heading {destination}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"{len(files)} Markdown files, {links} local links and {images} image descriptions checked")


if __name__ == "__main__":
    check()
