"""#112 Build one local, unresolved evidence request per component group. No network or delivery."""
from argparse import ArgumentParser
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILDS = ("106", "111", "116")
PLUGIN = "Windows/codec/_internal/cv2/opencv_videoio_ffmpeg510_64.dll"
PINS = {
    "inputs.json": "e5b1002c931b8e5412fae37459c548504a42bb565cfe63fbe2dbb7b1235266f6",
    "component-register.csv": "3b8b34ce3b738133c8824f71afd1ba81b0686788ebf9ad76f93359b4688a8801",
    "binary-map.csv": "34bf21d950f64e790901906dc746e5d1ed39d229f5116f27c7961152584e1e4d",
    "notice-hashes.json": "efdcbb098c72e5e09e9209d533b7041d08748d07d9356dec9640c6ac8fa2901e",
    "supplier/upstream.json": "eb4840363eb321fa325ff47650f56ede1393cb70448c5e06e559f3cd93b3762d",
}
REQUEST = [
    "Actual source release, archive URL and SHA-256, tag, commit and upstream inputs",
    "Patches, configuration, compile and link flags, compiler and reproducible build log",
    "Shipped or build-only role, static, dynamic and generated inputs by exact version",
    "Applicable license and NOTICE files with byte hashes and exact shipped locations",
    "Corresponding source, relinking or replacement material and redistribution conditions",
    "Supplier identity, dated evidence and outstanding gaps. Explain any inapplicable field",
]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(base):
    for file, expected in PINS.items():
        require(sha256((base / file).read_bytes()).hexdigest() == expected, "Changed " + file)

    def table(file):
        with (base / file).open(encoding="utf8", newline="") as f:
            return list(csv.DictReader(f))

    def read(file):
        return json.loads((base / file).read_bytes())

    return (table("supplier/groups.csv"), table("component-register.csv"), table("binary-map.csv"),
            read("inputs.json"), read("notice-hashes.json"), read("supplier/upstream.json"))


def assemble(groups, register, rows, inputs, notices, upstream):
    require(len(groups) == len(register) == 15, "Group count")
    require({g["id"] for g in groups} == {f"P{i:02}" for i in range(1, 16)}, "Group IDs")
    info = {item["group"]: item for item in register}
    require(len(info) == 15 and set(info) == {g["group"] for g in groups} == {r["group"] for r in rows},
            "Group coverage")
    require(len(rows) == len({r["path"] for r in rows}) == 155, "Path coverage")
    packets = {}
    for g in groups:
        require(set(g) == {"id", "group", "official_lead", "available_evidence", "scope", "supplier_gap",
                          "reviewer_question"} and all((v or "").strip() for v in g.values()), "Incomplete request")
        require(g["official_lead"].startswith("https://"), "Missing reference")
        packets[g["group"]] = {
            **g, **info[g["group"]], "status": "BLOCKED",
            "request_for_each_item": REQUEST, "items": []
        }
    counts = Counter()
    for row in rows:
        require(row["status"] == "BLOCKED", "No status change")
        plan = packets[row["group"]]
        leads = {n: notices[n] for n in row["notice_leads"].split(" | ")}
        reference = row["reference"]
        ref_hash = upstream["matched_archive_digests"].get(reference)
        if row["group"] == "Godot 4.6.3":
            ref_hash = upstream["godot_template_archive_from_prior_audit"]["sha256"]
        require(not row["member"] or ref_hash, "Missing archive reference")
        for build in BUILDS:
            artifact_hash = row["sha256_" + build]
            absent = row["path"] == PLUGIN and build != "106"
            require((artifact_hash == "ABSENT") == absent, "Unexpected absence")
            if absent:
                continue
            pin = inputs[build]
            plan["items"].append({
                "pr": int(build), "commit": pin["source"], "run": pin["run"],
                "artifact": pin["owner_id"], "zip_sha256": pin["owner_sha256"],
                "path": row["path"], "sha256": artifact_hash,
                "reference": reference, "reference_archive_sha256": ref_hash,
                "member": row["member"] or None, "notice_leads_only": leads
            })
            counts[build] += 1
    require(counts == {"106": 155, "111": 154, "116": 154}, "Build coverage")
    return {doc["id"]: doc for doc in packets.values()}


def write(packets, directory=None):
    if directory is not None:
        directory.mkdir()
    for code, doc in sorted(packets.items()):
        content = (json.dumps(doc, indent=2, ensure_ascii=False) + "\n").encode("utf8")
        if directory is not None:
            with (directory / (code + ".json")).open("xb") as f:
                f.write(content)
        print(code, len(doc["items"]), sha256(content).hexdigest(), doc["group"])
    print("155 paths, 463 present build/path pairs, 15 packets. All BLOCKED. No delivery.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="New local directory. Omit for digest report only.")
    write(assemble(*load(HERE.parent)), parser.parse_args().out)
