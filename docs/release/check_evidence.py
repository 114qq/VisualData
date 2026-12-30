"""Check the snapshot independently against local inputs. No live GitHub checks."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

import jsonschema
import yaml

from inventory import BUNDLE, MAPPING, SOURCE

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCHEMA = "3e92dddbc30cf7f6a02b80f0942b1a4cfd4fb1c26f1dfc4310afa9d613cafb93"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check_bom(schema, mapping, bom):
    require(digest(schema) == SCHEMA, "unexpected schema")
    require(digest(mapping) == MAPPING, "unexpected mapping")
    jsonschema.Draft7Validator(json.loads(schema)).validate(bom)
    root = bom["metadata"]["component"]
    require(root["hashes"] == [{"alg": "SHA-256", "content": BUNDLE}], "bundle")
    props = {p["name"]: p["value"] for p in root["properties"]}
    require(props["visualdata:source"] == SOURCE and
            props["visualdata:mapping-sha256"] == MAPPING and
            props["visualdata:review"] == "BLOCKED", "root properties")
    require(bom["compositions"] == [
        {"aggregate": "incomplete", "assemblies": [root["bom-ref"]]}], "scope")
    rows = list(csv.DictReader(io.StringIO(mapping.decode("utf-8"))))
    require(len(rows) == 155 and all(r["status"] == "BLOCKED" for r in rows), "status")
    expected = {r["path"]: (r["sha256_116"], r["group"])
                for r in rows if r["sha256_116"] != "ABSENT"}
    refs = {root["bom-ref"]}
    require(len(expected) == len(bom["components"]) == 154, "count")
    for item in bom["components"]:
        require(item["type"] == "file" and item["bom-ref"] not in refs, "component")
        refs.add(item["bom-ref"])
        sha, group = expected.pop(item["name"])
        require(item["hashes"] == [{"alg": "SHA-256", "content": sha}], "file")
        require({p["name"]: p["value"] for p in item["properties"]} ==
                {"visualdata:review": "BLOCKED", "visualdata:group": group}, "properties")
    require(not expected, "missing entries")
    print("CycloneDX 1.6 schema SHA-256", digest(schema))
    print("JSON schema OK, 155 blocked rows, 154 exact path/hash/group matches, unique refs")


def check_forms():
    for name in ("bug_report", "feature_request"):
        path = ROOT / ".github" / "ISSUE_TEMPLATE" / (name + ".yml")
        data = path.read_bytes()
        form = yaml.safe_load(data)
        require(form["name"] and form["description"], "form metadata")
        fields = form["body"]
        warning = fields[0]["attributes"]["value"]
        require(fields[0]["type"] == "markdown" and
                all(word in warning for word in ("public", "SECURITY.md", "个人文件",
                                                  "提示词", "凭据", "私人截图")), "warning")
        ids = set()
        for field in fields[1:]:
            require(field["id"] and field["id"] not in ids, "field id")
            ids.add(field["id"])
            require(field["attributes"]["label"], "field label")
        confirm = fields[-1]
        require(confirm["type"] == "checkboxes" and
                confirm["attributes"]["options"][0]["required"] is True, "confirmation")
        print("YAML and local content checks OK", path.relative_to(ROOT).as_posix(), digest(data))
    print("SECURITY.md SHA-256", digest((ROOT / "SECURITY.md").read_bytes()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schema", type=Path)
    parser.add_argument("mapping", type=Path)
    args = parser.parse_args()
    check_bom(args.schema.read_bytes(), args.mapping.read_bytes(),
              json.loads((HERE / "evidence" / "owner-116.cdx.json").read_bytes()))
    check_forms()
