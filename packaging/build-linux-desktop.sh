#!/usr/bin/env bash
# Build with the repository dependencies plus PyInstaller and Godot 4.6.3 templates.
set -euo pipefail

cd "$(dirname "$0")/.."
[[ $(uname -sm) == 'Linux x86_64' ]] || { echo "Linux x86_64 required" >&2; exit 1; }
[[ $(godot --version) == 4.6.3.stable.official* ]] || { echo "Godot 4.6.3 required" >&2; exit 1; }
[[ $# == 1 ]] || { echo "Usage: bash packaging/build-linux-desktop.sh NEW_DIRECTORY" >&2; exit 2; }
mkdir -- "$1"
out=$(realpath -- "$1")
name=VisualData-0.1-linux-x86_64
app="$out/$name"
mkdir "$app" "$out/qa" "$out/runtime"
git rev-parse HEAD > "$app/COMMIT.txt"
python -m PyInstaller --clean --noconfirm --distpath "$out/dist" --workpath "$out/work" packaging/vdcode-codec.spec
cp -a "$out/dist/vdcode-codec" "$app/codec"
cp -a packaging/samples packaging/VisualData-Linux.txt "$app/"
test -x "$app/codec/vdcode-codec"

# Stage separate projects. Only the QA PCK contains the test scene and its helpers.
project=godot/VDCodePrompt
mkdir "$out/source"
cp -a "$project"/{project.godot,export_presets.cfg,i18n,scripts,scenes} "$out/source/"
cp -a "$out/source" "$out/test-source"
cp -a "$project/tests" "$out/test-source/"
python - "$out/test-source" <<'PY'
import sys
from pathlib import Path

staging = Path(sys.argv[1])
scene = "res://tests/exported_codec_acceptance.tscn"
project = staging / "project.godot"
old = 'run/main_scene="res://scenes/main_redesign.tscn"'
text = project.read_text()
if text.count(old) != 1:
    raise SystemExit("unexpected production entry point")
project.write_text(text.replace(old, f'run/main_scene="{scene}"'))
presets = staging / "export_presets.cfg"
before, split, linux = presets.read_text().partition('[preset.1]\n')
if not split or 'name="Linux x86_64 Release"' not in linux:
    raise SystemExit("missing Linux preset")
linux = linux.replace('export_files=PackedStringArray(', f'export_files=PackedStringArray("{scene}", ', 1)
linux = linux.replace('include_filter="', 'include_filter="tests/desktop_workflow_checks.gd,tests/decode_test_waiter.gd,', 1)
presets.write_text(before + split + linux)
PY

export_app() {
    godot --headless --path "$1" --editor --import --quit
    godot --headless --path "$1" --export-release "Linux x86_64 Release" "$2/VisualData.x86_64"
    test -x "$2/VisualData.x86_64"
    test -s "$2/VisualData.pck"
}
export_app "$out/source" "$app"
export_app "$out/test-source" "$out/qa"
cmp "$app/VisualData.x86_64" "$out/qa/VisualData.x86_64"
cp "$out/qa/VisualData.pck" "$out/runtime/QA.pck"

(
    cd "$app"
    find . -type f ! -path './SHA256SUMS' -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS
)
tar -C "$out" -czf "$out/runtime/$name.tar.gz" "$name"
(
    cd "$out/runtime"
    sha256sum "$name.tar.gz" | tee "$name.tar.gz.sha256"
    stat -c '%n %s bytes' "$name.tar.gz"
)
