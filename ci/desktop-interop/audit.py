"""Audit exchanged files on a separate runner, after both desktop programs exit."""

import hashlib
import json
from pathlib import Path
import sys
import tarfile
import zipfile


PLATFORMS = ("Windows", "Linux")
MAXIMUM = bytes(i % 256 for i in range(3313))
FIXTURES = {
    "empty": b"",
    "binary": bytes([0, 255, 128, 13, 10, 65, 0]),
    "bom-mixed": "VisualData 中文\r\nsecond line\n".encode("utf-8-sig"),
    "maximum": MAXIMUM,
    "oversize": MAXIMUM + b"\0",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inspect_archive(root, system):
    folder = root / f"bundle-{system}"
    if system == "Windows":
        archive = folder / "VisualData-0.1-windows-x64.zip"
        with zipfile.ZipFile(archive) as release:
            pck = release.read("VDCodePrompt.pck")
            codec = release.read("codec/vdcode-codec.exe")
    else:
        name = "VisualData-0.1-linux-x86_64"
        archive = folder / f"{name}.tar.gz"
        with tarfile.open(archive, "r:gz") as release:
            pck = release.extractfile(f"{name}/VisualData.pck").read()
            codec = release.extractfile(f"{name}/codec/vdcode-codec").read()
    return {"package_sha256": digest(archive.read_bytes()), "pck_sha256": digest(pck),
            "codec_sha256": digest(codec), "archive": archive.name, "artifact": folder.name}


def read_run(root, system, role, commit, package):
    folder = root / f"exchange-{role}-{system}"
    record = json.loads((folder / "records.json").read_text(encoding="utf-8"))
    if not package or any(record.get(key) != package[key] for key in
                          ("package_sha256", "pck_sha256", "codec_sha256")):
        raise ValueError("archive, application or codec hash mismatch")
    if (record.get("source_commit"), record.get("os"), record.get("role")) != (commit, system, role):
        raise ValueError("source or runner mismatch")
    rows = record["rows"]
    if [row["fixture"] for row in rows] != list(FIXTURES):
        raise ValueError("missing, duplicate or unexpected fixtures")
    return {row["fixture"]: row for row in rows}


def check_row(root, producer, consumer, fixture, expected, runs, row):
    created = root / f"exchange-produce-{producer}"
    saved = root / f"exchange-consume-{consumer}"
    source = (created / f"{fixture}.bin").read_bytes()
    card = created / f"{fixture}.png"
    recovered = saved / f"{fixture}.recovered"
    row.update(source_bytes=len(source), source_sha256=digest(source))
    if source != expected:
        return "unexpected fixture contents"
    negative = fixture == "oversize"
    if recovered.is_file():
        actual = recovered.read_bytes()
        row.update(recovered_bytes=len(actual), recovered_sha256=digest(actual), byte_exact=actual == source)
    for system, role in [(producer, "produce"), (consumer, "consume")]:
        item = runs[system, role][fixture]
        if item["status"] != ("rejected" if negative else "passed"):
            return f"{role} failure: {item.get('reason', 'missing status')}"
        if item["source_sha256"] != row["source_sha256"] or item["source_bytes"] != len(expected):
            return "fixture provenance mismatch"
    if negative:
        if card.exists() or recovered.exists() or (created / recovered.name).exists():
            return "oversize output published"
        return ""
    if not card.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
        return "missing PNG signature"
    if not row["byte_exact"] or row["recovered_sha256"] != row["source_sha256"]:
        return "byte comparison failed"
    result = runs[consumer, "consume"][fixture]
    if any(result.get(key) != row[key] for key in ("recovered_bytes", "recovered_sha256", "byte_exact")):
        return "saved file differs from runtime record"
    return ""


def audit(root, commit, url):
    packages, runs, failures, rows = {}, {}, [], []
    for system in PLATFORMS:
        try:
            packages[system] = inspect_archive(root, system)
        except (OSError, KeyError, tarfile.TarError, zipfile.BadZipFile) as exc:
            failures.append(f"{system} archive: {exc}")
            packages[system] = {}
        for role in ("produce", "consume"):
            try:
                runs[system, role] = read_run(root, system, role, commit, packages[system])
                marker = root / f"exchange-{role}-{system}" / "completed.txt"
                if marker.read_text().strip() != "passed":
                    raise ValueError("invalid completion marker")
            except (OSError, KeyError, ValueError, TypeError) as exc:
                failures.append(f"{system} {role}: {exc}")

    for producer, consumer in [PLATFORMS, PLATFORMS[::-1]]:
        for fixture, expected in FIXTURES.items():
            row = {"fixture": fixture, "producer": producer, "consumer": consumer,
                   "producer_package_sha256": packages[producer].get("package_sha256"),
                   "consumer_package_sha256": packages[consumer].get("package_sha256"),
                   "source_bytes": None, "source_sha256": None, "recovered_bytes": None,
                   "recovered_sha256": None, "byte_exact": None, "result": "failed"}
            rows.append(row)
            try:
                reason = check_row(root, producer, consumer, fixture, expected, runs, row)
            except (OSError, KeyError, TypeError) as exc:
                reason = f"missing or invalid evidence: {exc}"
            if reason:
                row["reason"] = reason
                failures.append(f"{producer} to {consumer} {fixture}: {reason}")
            else:
                row["result"] = "rejected" if fixture == "oversize" else "passed"
    return {"source_commit": commit, "workflow": url, "packages": packages, "rows": rows,
            "errors": failures, "status": "failed" if failures else "passed"}


def markdown(report):
    lines = ["# Desktop package interchange · #60", "",
             f"[Workflow]({report['workflow']}) · `{report['source_commit']}` · **{report['status']}**", ""]
    for system, package in report["packages"].items():
        lines.append(f"- {system} · `bundle-{system}` · `{package.get('archive', 'missing')}` "
                     f"· SHA-256 `{package.get('package_sha256', 'unavailable')}`")
    lines.extend(["", "| From → to | Fixture | Input | Saved | Bytes and SHA-256 |",
                  "|---|---|---:|---:|---|"])
    for row in report["rows"]:
        count = row["recovered_bytes"]
        lines.append(f"| {row['producer']} → {row['consumer']} | {row['fixture']} | {row['source_bytes']} "
                     f"| {count if count is not None else '—'} | {row['result']} |")
    lines.extend(["", "The 3314-byte case must be rejected without a card or saveable result. "
                  "The comparison uses original and saved payloads. PNG compression may differ.",
                  "", "Raw evidence is in `exchange-produce-Windows`, `exchange-produce-Linux`, "
                  "`exchange-consume-Windows` and `exchange-consume-Linux`. "
                  "The `exchange-report` artifact contains this report and `manifest.json`.",
                  "", "Linux ran offline in a container. Windows used a System32-only PATH. "
                  "Both used release executables, a test startup scene, mounted original product packs "
                  "and their bundled codecs. Software test only."])
    if report["errors"]:
        lines.extend(["", "## Failed checks", ""] + [f"- {error}" for error in report["errors"]])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    root, destination, commit, url = sys.argv[1:]
    result = audit(Path(root), commit, url)
    out = Path(destination)
    out.mkdir(parents=True, exist_ok=True)
    manifest = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    summary = markdown(result)
    (out / "manifest.json").write_text(manifest, encoding="utf-8")
    (out / "report.md").write_text(summary, encoding="utf-8")
    print("BEGIN MANIFEST\n" + manifest + "END MANIFEST")
    print("BEGIN REPORT\n" + summary + "END REPORT")
    sys.exit(0 if result["status"] == "passed" else 1)
