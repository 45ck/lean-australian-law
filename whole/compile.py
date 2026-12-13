"""Elaborate each generated volume separately. Run inside lake env after building the library."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from time import monotonic
import argparse
import json
import subprocess

from whole.pack import HERE, file_hash, require


def compile_all(src, dest, jobs):
    expected = json.loads((HERE / "modules.json").read_bytes())
    manifest = (src / "modules.json").read_bytes()
    require(sha256(manifest).hexdigest() == expected["manifest_sha256"], "generated manifest drift")
    pages = json.loads(manifest)
    require(len(pages) == expected["modules"], "volume count")
    dest.mkdir(exist_ok=True, parents=True)
    version = subprocess.check_output(["lean", "--version"], text=True).strip()
    print(version, flush=True)
    start = monotonic()

    def compile_one(entry):
        name, digest, declarations = entry
        path = src / (name+".lean")
        require(file_hash(path) == digest, f"source drift in {name}")
        output = dest / (name+".olean")
        result = subprocess.run(["lean", "-j1", "-R", str(src), "-o", str(output), str(path)],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if result.returncode != 0:
            print(f"FAILED {name}: {result.returncode}", flush=True)
            (dest / (name+".log")).write_bytes(result.stdout[:8192])
            return 0
        require(output.is_file() and output.stat().st_size, f"missing {name} output")
        return len(declarations)

    total = 0
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for i, count in enumerate(pool.map(compile_one, pages), 1):
            total += count
            if i % 5 == 0 or i == len(pages):
                print(f"{i}/{len(pages)} modules processed, {total} definitions, {monotonic()-start:.1f}s", flush=True)
    require(total == expected["definitions"], "one or more modules failed")
    print("All volumes built")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    compile_all(args.source, args.dest, args.jobs)
