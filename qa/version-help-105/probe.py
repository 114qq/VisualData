"""Headless checks against a trusted Windows export in a new test directory."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess

HERE = Path(__file__).resolve().parent


def invoke(command, log, env, marker=None):
    # Release players can exit 0 even on GDScript parse errors.
    result = subprocess.run([*command, "--log-file", log], env=env, timeout=120,
                            capture_output=True)
    data = log.read_text(encoding="utf-8") if log.exists() else ""
    print(log.name, "exit", result.returncode, flush=True)
    for line in data.splitlines():
        if "ERROR:" in line or "PASS" in line or "FAIL" in line or "WARNING:" in line:
            print(line)
    if (result.returncode or "Godot Engine" not in data or "ERROR:" in data or
            "FAIL" in data or (marker and marker not in data)):
        raise RuntimeError(f"Invalid output in {log.name}")


def main():
    parser = argparse.ArgumentParser()
    for name in ("godot", "export", "work"):
        parser.add_argument(name, type=lambda value: Path(value).resolve())
    parser.add_argument("revision", help="commit used to export the local build")
    args = parser.parse_args()
    if not re.fullmatch("[0-9a-f]{40}", args.revision):
        parser.error("Use a full lowercase SHA")
    root = args.work
    root.mkdir()
    project = root / "probe"
    project.mkdir()
    env = dict(os.environ, APPDATA=str(root / "profile"), LOCALAPPDATA=str(root / "local"))
    for name in ("APPDATA", "LOCALAPPDATA"):
        Path(env[name]).mkdir()
    exe = root / "VDCodePrompt.exe"
    pack = root / "VDCodePrompt.pck"
    for path in (exe, pack):
        shutil.copyfile(args.export / path.name, path)
        print(path.name, path.stat().st_size, hashlib.sha256(path.read_bytes()).hexdigest())
    if (args.export / "SOURCE_COMMIT.txt").exists():
        raise RuntimeError("Use a fresh, untagged export")
    invoke([exe, "--headless", "--quit-after", "8"], root / "startup.log", env)
    # Export only a separate QA entry point, with no copies of application source.
    (project / "project.godot").write_text(
        'config_version=5\n[application]\nconfig/name="Help QA"\nrun/main_scene="res://probe.tscn"\n'
        '[rendering]\nrenderer/rendering_method="gl_compatibility"\n', encoding="utf-8")
    (project / "probe.tscn").write_text(
        '[gd_scene load_steps=2 format=3]\n[ext_resource type="Script" path="res://read_about.gd" id="1"]\n'
        '[node name="Probe" type="Node"]\nscript = ExtResource("1")\n', encoding="utf-8")
    (project / "export_presets.cfg").write_text(
        '[preset.0]\nname="QA"\nplatform="Windows Desktop"\nexport_filter="all_resources"\n'
        'runnable=true\ninclude_filter=""\nexclude_filter=""\nexport_path=""\n'
        'script_export_mode=2\n[preset.0.options]\nbinary_format/embed_pck=false\n', encoding="utf-8")
    shutil.copyfile(HERE / "read_about.gd", project / "read_about.gd")
    editor = [args.godot, "--headless", "--path", project]
    invoke([*editor, "--editor", "--import", "--quit"], root / "import.log", os.environ)
    invoke([*editor, "--export-pack", "QA", root / "Probe.pck"], root / "pack.log", os.environ)
    # Same release player bytes with a different name so it boots Probe.pck.
    probe = root / "Probe.exe"
    shutil.copyfile(exe, probe)
    for label, content in (("absent", None), ("valid", args.revision), ("invalid", "bad revision")):
        case = root / label
        case.mkdir()
        for path in (probe, root / "Probe.pck", pack):
            shutil.copyfile(path, case / path.name)
        if content:
            (case / "SOURCE_COMMIT.txt").write_text(content + "\n", encoding="ascii")
        env.update(QA_EXPECTED_COMMIT=args.revision if label == "valid" else "",
                   QA_NEW_PREFS=str(case / "preferences.cfg"))
        invoke([case / probe.name, "--headless", "--quit-after", "120"], case / (label + ".log"),
               env, marker="PASS exported About label")
    print("PASS three metadata cases using the unmodified application resource pack")


if __name__ == "__main__":
    main()
