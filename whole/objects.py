"""Read generated Lean objects as a consumer and compare every byte with the archive pin."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from whole.library import ROOT, index
from whole.pack import HERE, require, file_hash


def plan(source, dest, rows, pin):
    manifest = (source / "modules.json").read_bytes()
    require(sha256(manifest).hexdigest() == pin["manifest_sha256"], "manifest changed")
    pages = json.loads(manifest)
    require(len(pages) == pin["modules"], "module count")
    ordered, outputs = [], []
    pos = 0
    for i, (name, digest, members) in enumerate(pages):
        require(name == f"V{i:05}" and members, "invalid volume sequence")
        require(file_hash(source / (name+".lean")) == digest, "source changed")
        obj = dest / (name+".olean")
        require(obj.is_file() and obj.stat().st_size, "missing object "+name)
        names = []
        for key, declaration in members:
            require(pos < len(rows) and (key, declaration) ==
                    (rows[pos]["id"], "LocalLaw.d"+str(rows[pos]["offset"])), "wrong edition or offset")
            names.append(declaration.split(".")[-1])
            pos += 1
        ordered.append(" ".join([name, *names]))
        outputs.append((name, obj.stat().st_size, file_hash(obj)))
    require(pos == pin["definitions"] == len(rows), "missing definition")
    return ordered, outputs


class InterruptedImport(RuntimeError):
    """A killed importer can leave partial stdout. Never commit its hash state."""


def consume(lines, directory, env, digest, size):
    trial = digest.copy()
    length = size
    try:
        for block in extract(lines, directory, env):
            trial.update(block)
            length += len(block)
        return trial, length
    except InterruptedImport:
        if len(lines) == 1:
            raise
        cut = len(lines) // 2
        print("Retrying killed batch in smaller groups", len(lines), cut, flush=True)
        left, pos = consume(lines[:cut], directory, env, digest, size)
        return consume(lines[cut:], directory, env, left, pos)


def extract(lines, directory, env):
    names = directory / "load.txt"
    names.write_text("\n".join(lines)+"\n")
    count = sum(line.count(" ") for line in lines)
    with (directory/"errors").open("wb") as log:
        with subprocess.Popen(["lean", "-j1", "--run", "ObjectCheck.lean", str(names)],
                              cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=log) as process:
            for buf in iter(lambda: process.stdout.read(1 << 20), b""):
                yield buf
            status = process.wait()
    result = (directory/"errors").read_text()
    if status == -9:
        raise InterruptedImport(f"SIGKILL while importing {lines[0].split()[0]} and group of {len(lines)}")
    require(status == 0 and f"imported {len(lines)} {count}" in result.splitlines(),
            f"Lean object read failed ({status}): "+result[:500])


def verify(folder, src, dest, chunk):
    pin = json.loads((HERE/"modules.json").read_bytes())
    report = json.loads((HERE/"books.json").read_bytes())
    lines, obj = plan(src, dest, index(folder), pin)
    require(1 <= chunk <= len(lines), "invalid batch size")
    env = os.environ.copy()
    env["LEAN_PATH"] = os.pathsep.join([str(ROOT/".lake/build/lib/lean"), str(dest.resolve())])
    version = subprocess.check_output(["lean", "--version"], cwd=ROOT, text=True).strip()
    require(re.search(r"version 4\.35\.0,", version), "toolchain drift")
    h, size = sha256(), 0
    with TemporaryDirectory() as temp:
        for i in range(0, len(lines), chunk):
            batch = lines[i:i+chunk]
            h, size = consume(batch, Path(temp), env, h, size)
            print(i+len(batch), "modules imported,", size, "bytes", flush=True)
    require(h.hexdigest() == report["framed_sha256"] and size == report["archive_bytes"],
            "object text differs from pinned archive")
    data = {**pin, "framed_sha256":h.hexdigest(), "bytes":size}
    (dest/"objects.json").write_text(json.dumps({"lean":version, "outputs":obj, "check":data}, indent=2)+"\n")
    return data


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("source", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--batch", type=int, default=8)
    p.add_argument("--record", action="store_true")
    a = p.parse_args()
    result = verify(a.folder, a.source, a.dest, a.batch)
    path = HERE/"objects.json"
    if a.record:
        path.write_text(json.dumps(result, indent=2, sort_keys=True)+"\n")
    require(json.loads(path.read_bytes()) == result, "receipt changed")
    print(result)
