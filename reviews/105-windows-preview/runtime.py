"""#105 recheck the selected build on Windows with the reviewed #110 modules on PYTHONPATH."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from zipfile import ZipFile

from audit import ROOT, check, inventory, measure, sha, templates, verify, verify_engines


def run(archive, inputs, godot, pr="111"):
    refs = json.loads(Path(__file__).with_name("inputs.json").read_bytes())
    pin = refs[pr]
    prior = json.loads((ROOT / "evidence" / "runtime-evidence.json").read_bytes())
    check(prior["source"] == refs["106"]["source"], "Wrong baseline")
    verify(archive, pin["owner_sha256"], pin["owner_bytes"])
    with ZipFile(archive) as z:
        check(json.loads(z.read("SOURCES.json"))["source"] == pin["source"], "Wrong owner source")
        members = [p.filename for p in z.infolist() if not p.is_dir()]
        check(len(members) == len(set(p.casefold() for p in members)), "Duplicate owner names")
        expected = z.read("SHA256SUMS").decode().splitlines()
        sums = {line[66:]: line[:64] for line in expected}
        check(len(expected) == len(sums) == pin["indexed_files"] and set(members) == set(sums) | {"SHA256SUMS"},
              "Unexpected member set")
        check(all(sha(z.read(k)) == h for k, h in sums.items()), "Owner inventory mismatch")
        files = templates(inputs, inputs / "templates")
        check({k: sha(v) for k, v in files.items()} == prior["template_inputs"], "Template mismatch")
        result = measure(godot, True, z.read)
        matched = verify_engines(sums, files, result)
        rows, notices = inventory(sums, inputs, matched, z.read)
    check(notices == prior["windows_dependency_notices"], "Notice sources changed")
    old = {row["path"]: row["sha256"] for row in prior["windows_native"]}
    new = {row["path"]: row["sha256"] for row in rows}
    removed = old.keys() - new.keys()
    changed = [k for k in new if old.get(k) != new[k]]
    check(removed == {"Windows/codec/_internal/cv2/opencv_videoio_ffmpeg510_64.dll"}
          and changed == ["Windows/codec/vdcode-codec.exe"] and not new.keys() - old.keys(),
          "Unreviewed native difference")
    counts = Counter(row["category"] for row in rows)
    print("Owner source", pin["source"], "checked files", len(sums))
    print("Windows native", len(rows), dict(counts), "matched dependency notices", len(notices))
    print("Removed", sorted(removed), "Regenerated", changed)
    print("Matched #110 template inputs", len(files), "verified engine files", len(matched))
    print("Runtime", json.dumps(result, ensure_ascii=False, sort_keys=True))
    print("No distribution clearance.")


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    for arg in ("archive", "inputs", "godot"):
        cli.add_argument(arg, type=Path)
    cli.add_argument("--pr", choices=("111", "116"), default="111")
    args = cli.parse_args()
    run(args.archive, args.inputs, args.godot, args.pr)
