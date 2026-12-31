"""Cross-check the draft tables against the pinned Git objects and arithmetic output."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = ROOT / "specification"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8").strip()


def verify_files(ref, expected):
    for path, sha in expected.items():
        found = git("rev-parse", ref + ":" + path)
        if found != sha:
            raise ValueError(f"{path} differs at {ref}")
    print(ref, len(expected), "blobs matched")


def main():
    manifest = json.loads((SPEC / "M001-REV0-SOURCE-MANIFEST.json").read_bytes())
    ref = manifest["source_commit"]
    if git("rev-parse", ref + "^{tree}") != manifest["source_tree"]:
        raise ValueError("baseline tree mismatch")
    print("source tree", manifest["source_tree"])
    verify_files(ref, manifest["source_files"])
    candidate = manifest["current_product_candidate"]
    verify_files(candidate["head_commit"], candidate["unchanged_core_blobs"])

    draft = (SPEC / "M001-REV0-COMPATIBILITY-SPEC-v0.1.md").read_text(encoding="utf-8")
    tables = [[field.strip() for field in row.strip("|").split("|")]
              for row in draft.splitlines() if row.startswith("| ") and row.endswith("|")]

    def check_table(width, expected):
        actual = [row for row in tables if len(row) == width and row[0] in {"64", "96", "128", "192"}]
        if actual != expected:
            raise ValueError(f"{width}-column table mismatch")
        print(width, "columns", len(actual), "exact rows")

    rows = json.loads((ROOT / manifest["arithmetic_check"]).read_bytes())["capacity_rows"]
    check_table(8, [[str(r["G"]), str(r["N"]), f'{r["data_cells"]:,}', str(r["RS_blocks"]),
                     f'{r["encoded_bytes"]:,}', f'{r["max_payload_bytes"]:,} B',
                     str(r["unused_data_cells"]), f'{r["header_slots"]:,}'] for r in rows])
    check_table(4, [[str(r["G"]), str(r["RS_blocks"]), f'{r["encoded_bytes"]:,}',
                     str(r["profile3_multiplier"])] for r in rows])
    cases = json.loads(git("show", ref + ":research/A0/vectors.json"))["cases"]
    vectors = []
    for record in cases:
        data = bytes.fromhex(record["payload"])
        label = f'\u201c{data.decode()}\u201d ({len(data)} bytes)' if data else "empty"
        vectors.append([str(record["g"]), str(record["profile"]), label, record["header"],
                        str(record["a"]), str(record["header_slots"]), record["frame_sha256"],
                        record["first_parity"], record["matrix_sha256"]])
    check_table(9, vectors)
    print("PASS provenance, capacity, profile 3 and compact examples")


if __name__ == "__main__":
    main()
