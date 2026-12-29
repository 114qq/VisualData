"""Download the two immutable outer ZIPs from this workflow run only."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import time


def api(endpoint, dest=None):
    cmd = ["gh", "api", endpoint]
    if dest is None:
        return json.loads(subprocess.check_output(cmd, timeout=90))
    with dest.open("wb") as stream:
        subprocess.run(cmd, stdout=stream, check=True, timeout=240)


def obtain(repo, run, source, output):
    if repo != "114qq/VisualData":
        raise ValueError("Unexpected repository")
    output.mkdir(parents=True, exist_ok=False)
    expected = {"windows": f"VisualData-P0-Windows-{source}", "web": f"VisualData-Web-{source}"}
    root = f"repos/{repo}/actions"
    for attempt in range(6):
        rows = api(f"{root}/runs/{run}/artifacts?per_page=100")["artifacts"]
        if set(expected.values()) <= {r["name"] for r in rows}:
            break
        time.sleep(5)
    builds = {}
    for platform, name in expected.items():
        row, = [r for r in rows if r["name"] == name]
        if not row.get("workflow_run"):
            row = api(f"{root}/artifacts/{int(row['id'])}")
        provenance = row["workflow_run"]
        expiry = datetime.fromisoformat(row["expires_at"].replace("Z", "+00:00"))
        if (row["name"] != name or provenance["id"] != run or provenance["head_sha"] != source or row["expired"]
                or expiry <= datetime.now(timezone.utc)):
            raise ValueError(f"Wrong run, source or expiry for {name}")
        dest = output / (platform + ".zip")
        api(f"{root}/artifacts/{int(row['id'])}/zip", dest)
        digest = sha256(dest.read_bytes()).hexdigest()
        if dest.stat().st_size != row["size_in_bytes"] or row["digest"] != "sha256:" + digest:
            raise ValueError(f"Archive mismatch for {name}")
        builds[platform] = dict(run=run, id=row["id"], name=name, source=source,
                                bytes=row["size_in_bytes"], sha256=digest,
                                created=row["created_at"], expires=row["expires_at"])
        print(name, row["id"], digest, row["expires_at"])
    (output / "builds.json").write_text(json.dumps(builds, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("repo")
    cli.add_argument("run", type=int)
    cli.add_argument("source")
    cli.add_argument("output", type=Path)
    obtain(**vars(cli.parse_args()))
