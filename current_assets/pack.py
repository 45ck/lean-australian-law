"""Preserve pinned EPUB images as compiled Lean assets and verify decoded bytes."""
from __future__ import annotations

import argparse
import base64
from hashlib import sha256
import json
import os
from pathlib import Path
import posixpath
import re
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
import zipfile

from current import acquire
from whole.library import literal
from whole.pack import require, file_hash

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SOURCE_FIELDS = ("titleId", "registerId", "uniqueTypeNumber", "volumeNumber",
                 "rectificationVersionNumber", "memberPath")
FIELDS = (*SOURCE_FIELDS, "mediaType", "byteCount", "sha256", "encoding", "payload")
IDENTIFIER = re.compile(r"[A-Z][0-9]{4}[A-Z][0-9]{5}")


def digest(raw):
    return sha256(raw).hexdigest()


def encode(item):
    return (json.dumps(item, ensure_ascii=False, sort_keys=True, indent=2)+"\n").encode()


def identity(row):
    return tuple(row[k] for k in SOURCE_FIELDS)


def key(row):
    return ("federal_register_of_legislation:{registerId}/epub/{uniqueTypeNumber}/"
            "{volumeNumber}/{rectificationVersionNumber}/asset/{memberPath}").format(**row)


def source_rows(cache, acts):
    """The supplied receipt is frozen once. Recheck both ZIP and member bytes."""
    seen = set()
    for title, item in sorted(acts.items()):
        require(item["version"]["titleId"] == title and bool(IDENTIFIER.fullmatch(title)),
                "Act source identity changed")
        for document in item["documents"]:
            meta, content = document["metadata"], document["content"]
            require(meta["titleId"] == title and meta["registerId"] == item["version"]["registerId"] and
                    bool(IDENTIFIER.fullmatch(meta["registerId"])), "document source identity changed")
            require(all(type(meta[f]) is int and meta[f] >= 0 for f in SOURCE_FIELDS[2:5]),
                    "invalid document selector")
            require(content["url"] == acquire.source_url(meta), "document source URL changed")
            path = cache/acquire.filename(meta)
            require(file_hash(path) == content["sha256"] and
                    path.stat().st_size == content["bytes"] == meta["sizeInBytes"], "EPUB source changed")
            parsed = acquire.epub(path)
            require(all(parsed[k] == content[k] for k in ("package", "spine", "members", "images")),
                    "EPUB member receipt changed")
            members = {p["path"]: p for p in content["members"]}
            require(len(members) == len(content["members"]), "duplicate source member")
            with zipfile.ZipFile(path) as archive:
                package = content["package"]
                root = ET.fromstring(archive.read(package))
                media = {}
                for entry in root.findall('./{http://www.idpf.org/2007/opf}manifest/{http://www.idpf.org/2007/opf}item'):
                    member = acquire.member_name(posixpath.dirname(package), entry.attrib["href"])
                    kind = entry.attrib["media-type"]
                    require(member not in media or media[member] == kind, "conflicting member MIME types")
                    media[member] = kind
                image_paths = content["images"]
                require(len(image_paths) == len(set(image_paths)), "duplicate recorded image")
                require(set(image_paths) == {p for p,m in media.items() if m.startswith("image/")},
                        "recorded images incomplete")
                for member in sorted(image_paths):
                    require(member in members and member in media, "missing image member")
                    raw = archive.read(member)
                    pin = members[member]
                    require(len(raw) == pin["bytes"] and digest(raw) == pin["sha256"], "image member changed")
                    row = {f:meta[f] for f in SOURCE_FIELDS[:-1]}
                    row.update(memberPath=member, mediaType=media[member], byteCount=len(raw),
                               sha256=digest(raw), encoding="base64", raw=raw)
                    require(identity(row) not in seen, "duplicate image identity")
                    seen.add(identity(row))
                    yield row


def freeze():
    """Read the acquisition API once, rejecting a capture replaced during the read."""
    source = ROOT/"current/capture.json"
    before = source.read_bytes()
    acts, pin = acquire.read()
    require(before == source.read_bytes() and json.loads(before) == pin, "capture changed during asset read")
    return acts, digest(before)


def fetch_pinned(cache, acts):
    """Rebuild a ZIP cache from the recorded selectors, without querying current versions."""
    cache.mkdir(parents=True, exist_ok=True)
    for item in acts.values():
        for document in item["documents"]:
            meta, expected = document["metadata"], document["content"]
            require(acquire.source_url(meta) == expected["url"], "pinned download URL differs")
            path = cache/acquire.filename(meta)
            if path.exists():
                require(file_hash(path) == expected["sha256"] and path.stat().st_size == expected["bytes"],
                        "cached pinned EPUB bytes changed")
                continue
            got = acquire.download(meta,cache,True)
            require(got["sha256"] == expected["sha256"] and got["bytes"] == expected["bytes"],
                    "pinned EPUB bytes changed at source")
    # The new HTTP Date records the later download. The original observation's
    # metadata and date remain unchanged; no claim of current legal force follows.


def serialised(row):
    return {**{k:row[k] for k in FIELDS if k != "payload"},
            "payload":base64.b64encode(row["raw"]).decode("ascii")}


def validate_record(record, expected):
    require(set(record) == set(FIELDS), "asset output schema changed")
    require(identity(record) == identity(expected), "asset source identity changed")
    require(record["encoding"] == "base64" and record["mediaType"] == expected["mediaType"] and
            type(record["byteCount"]) is int and record["byteCount"] == expected["byteCount"] and
            record["sha256"] == expected["sha256"], "asset metadata changed")
    try:
        raw = base64.b64decode(record["payload"], validate=True)
    except (TypeError, ValueError) as exc:
        raise ValueError("invalid base64 asset") from exc
    require(base64.b64encode(raw).decode("ascii") == record["payload"], "noncanonical base64 asset")
    require(len(raw) == expected["byteCount"] and digest(raw) == expected["sha256"] and
            raw == expected["raw"], "asset bytes changed")
    return raw


def verify_records(records, expected):
    count, size = 0, 0
    h = sha256()
    for record in records:
        require(count < len(expected), "too many imported images")
        row = expected[count]
        raw = validate_record(record, row)
        # The digest binds each image to its source. It is not just a concatenation of pixels.
        h.update(encode({k:row[k] for k in FIELDS if k != "payload"}))
        h.update(raw)
        count += 1
        size += len(raw)
    require(count == len(expected), "imported image count differs")
    return dict(images=count, image_bytes=size, source_bound_sha256=h.hexdigest())


def generate(rows, dest, capture_sha256, budget=2*1024*1024):
    require(rows and budget > 0, "empty image corpus or invalid module budget")
    dest.mkdir(parents=True, exist_ok=True)
    sources = dest/"source"
    sources.mkdir(exist_ok=True)
    expected = verify_records((serialised(r) for r in rows), rows)
    namespace = "ImageCapture_"+expected["source_bound_sha256"][:16]
    prefix = "import CapturedAsset\nopen BinaryAssets\nnamespace "+namespace+"\n"
    suffix = "end "+namespace+"\n"
    overhead = len((prefix+suffix).encode())
    modules, lines, members, used = [], [], [], 0

    def flush():
        if not lines:
            return
        module = f"Images{expected['source_bound_sha256'][:16]}V{len(modules):04}"
        raw = (prefix+"".join(lines)+suffix).encode()
        require(len(raw) <= budget, "asset module exceeds byte budget")
        (sources/(module+".lean")).write_bytes(raw)
        modules.append(dict(name=module,sha256=digest(raw),bytes=len(raw),members=list(members)))
        lines.clear()
        members.clear()

    for i,row in enumerate(rows):
        encoded = serialised(row)["payload"]
        source = ", ".join(literal(row[k]) if isinstance(row[k],str) else str(row[k]) for k in SOURCE_FIELDS)
        line = (f"def a{i} : Asset := ⟨⟨{source}⟩, {literal(row['mediaType'])}, {row['byteCount']}, "
                f"{literal(row['sha256'])}, .base64, {literal(encoded)}⟩\n")
        length = len(line.encode())
        require(length+overhead <= budget, "single image exceeds module byte budget; increase --module-bytes")
        if used and used+length+overhead > budget:
            flush()
            used = 0
        lines.append(line)
        members.append(dict(name="a"+str(i), index=i, source=key(row), bytes=row["byteCount"], sha256=row["sha256"]))
        used += length
    flush()
    index = [{k:r[k] for k in FIELDS if k != "payload"} for r in rows]
    manifest = dict(namespace=namespace,modules=modules,index=index,
                    module_byte_budget=budget,
                    capture_sha256=capture_sha256,expected=expected,
                    asset_type_sha256=file_hash(HERE/"CapturedAsset.lean"),
                    importer_sha256=file_hash(HERE/"ImportAssets.lean"))
    (dest/"manifest.json").write_bytes(encode(manifest))
    return manifest


def json_row(line):
    def unique(pairs):
        require(len(pairs) == len({k for k,v in pairs}), "duplicate asset output key")
        return dict(pairs)
    try:
        return json.loads(line, object_pairs_hook=unique)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid asset output JSON") from exc


def compile_import(rows, dest, manifest):
    require(file_hash(HERE/"CapturedAsset.lean") == manifest["asset_type_sha256"] and
            file_hash(HERE/"ImportAssets.lean") == manifest["importer_sha256"], "asset support code changed")
    built = dest/"built"
    built.mkdir(exist_ok=True)
    env = os.environ.copy()
    env["LEAN_PATH"] = os.pathsep.join([str(built.resolve()),str(ROOT/".lake/build/lib/lean")])
    lean = subprocess.check_output(["lean","--version"],text=True).strip()
    require(re.search(r"version 4\.35\.0,",lean), "asset toolchain drift")
    subprocess.run(["lean","-j1","-R",str(HERE),"-o",str(built/"CapturedAsset.olean"),
                    str(HERE/"CapturedAsset.lean")],cwd=ROOT,env=env,check=True)
    index, objects = 0, []
    totals = dict(images=0,image_bytes=0)
    stream_hash = sha256()
    with TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for module in manifest["modules"]:
            path = dest/"source"/(module["name"]+".lean")
            require(file_hash(path) == module["sha256"], "generated asset source changed")
            obj = built/(module["name"]+".olean")
            subprocess.run(["lean","-j1","-R",str(dest/"source"),"-o",str(obj),str(path)],
                           cwd=ROOT,env=env,check=True)
            plan = tmp/"plan.txt"
            members = module["members"]
            require(members and [r["index"] for r in members] == list(range(index,index+len(members))),
                    "missing or reordered generated image")
            plan.write_text(module["name"]+" "+" ".join(r["name"] for r in members)+"\n")
            stdout, stderr = tmp/"imported.jsonl", tmp/"stderr"
            with stdout.open("wb") as out, stderr.open("wb") as err:
                status = subprocess.run(["lean","-j1","--run",str(HERE/"ImportAssets.lean"),
                                         str(plan),manifest["namespace"]],cwd=ROOT,env=env,
                                        stdout=out,stderr=err).returncode
            log = stderr.read_text()
            require(status == 0 and f"assets imported 1 {len(members)}" in log.splitlines(),
                    "compiled asset import failed: "+log[:500]+stdout.read_text()[:300])
            batch = rows[index:index+len(members)]
            with stdout.open() as f:
                observed = (json_row(line) for line in f)
                result = verify_records(observed,batch)
            # Rebuild one global source-bound digest from independently decoded outputs.
            with stdout.open() as f:
                for actual, expected in zip((json_row(line) for line in f),batch,strict=True):
                    raw = validate_record(actual,expected)
                    stream_hash.update(encode({k:expected[k] for k in FIELDS if k != "payload"}))
                    stream_hash.update(raw)
            totals["images"] += result["images"]
            totals["image_bytes"] += result["image_bytes"]
            index += len(members)
            objects.append(dict(name=module["name"],bytes=obj.stat().st_size,sha256=file_hash(obj)))
            print("Imported images",index,"of",len(rows),flush=True)
    require(index == len(rows) == len(manifest["index"]), "final image count differs")
    totals["source_bound_sha256"] = stream_hash.hexdigest()
    require(totals == manifest["expected"], "compiled image stream differs")
    (dest/"objects.json").write_bytes(encode(objects))
    return dict(**totals,modules=len(objects),capture_sha256=manifest["capture_sha256"],
                module_byte_budget=manifest["module_byte_budget"],
                largest_module_bytes=max(m["bytes"] for m in manifest["modules"]),
                manifest_sha256=file_hash(dest/"manifest.json"),
                asset_type_sha256=manifest["asset_type_sha256"],importer_sha256=manifest["importer_sha256"],
                lean=lean,encoding="base64",scope="recorded EPUB image members")


def run():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache",type=Path)
    p.add_argument("destination",type=Path)
    p.add_argument("--compile",action="store_true")
    p.add_argument("--record",action="store_true")
    p.add_argument("--fetch",action="store_true",help="download missing pinned EPUBs into the chosen cache")
    p.add_argument("--module-bytes",type=int,default=2*1024*1024)
    a = p.parse_args()
    require(not a.record or a.compile,"compile before recording image evidence")
    acts,capture_hash = freeze()
    if a.fetch:
        fetch_pinned(a.cache.resolve(),acts)
    rows = list(source_rows(a.cache.resolve(),acts))
    manifest = generate(rows,a.destination.resolve(),capture_hash,a.module_bytes)
    if a.compile:
        report = compile_import(rows,a.destination.resolve(),manifest)
        report.update(acts=len(acts),epubs=sum(len(item["documents"]) for item in acts.values()))
        proof = HERE/"proof.json"
        if a.record:
            proof.write_bytes(encode(report))
        require(json.loads(proof.read_bytes()) == report,"compiled image evidence changed")
        print(json.dumps(report,indent=2,sort_keys=True))
    else:
        print(json.dumps(manifest["expected"],indent=2,sort_keys=True))


if __name__ == "__main__":
    run()
