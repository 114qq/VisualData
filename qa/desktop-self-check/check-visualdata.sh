#!/usr/bin/env bash
# Keep diagnostics for the operator. Never reuse a destination.
set -euo pipefail
stage="locating the Linux package and samples"
trap 'echo "FAIL - VisualData offline check stopped while $stage" >&2' ERR
here=$(cd -- "$(dirname -- "$0")" && pwd)
app="$here"
if [[ ! -x "$app/VisualData.x86_64" ]]; then
    app="$here/VisualData-0.1-linux-x86_64"
fi
codec="$app/codec/vdcode-codec"
source_file="$app/samples/binary.bin"
[[ -x "$app/VisualData.x86_64" && -s "$app/VisualData.pck" && -x "$codec" ]]
[[ -f "$source_file" && -s "$source_file.png" && $(stat -c %s -- "$source_file") == 7 ]]
stage="creating a fresh result folder"
work=$(mktemp -d "${TMPDIR:-/tmp}/VisualData-check-XXXXXXXX")
unset PYTHONHOME PYTHONPATH VDCODE_PYTHON XDG_DATA_HOME XDG_CONFIG_HOME XDG_CACHE_HOME
export HOME="$work"
printf 'VisualData - offline PNG check\nResults in "%s"\n' "$work"
stage="starting the desktop application"
"$app/VisualData.x86_64" --headless --quit-after 8 >"$work/startup.log" 2>&1
grep -Fq 'Godot Engine' "$work/startup.log"
if grep -Eq 'ERROR:|FAIL:' "$work/startup.log"; then false; fi
echo '[1/3] Desktop started'
stage="checking the supplied PNG against binary.bin"
"$codec" decode --image "$source_file.png" --output "$work/sample.bin" >"$work/check.log" 2>&1
cmp -s -- "$source_file" "$work/sample.bin"
echo '[2/3] Sample PNG matches the original file'
stage="creating and saving a new PNG"
"$codec" encode --input "$source_file" --output "$work/new.png" >>"$work/check.log" 2>&1
"$codec" save-png --input "$work/new.png" --output "$work/attachment.png" >>"$work/check.log" 2>&1
cmp -s -- "$work/new.png" "$work/attachment.png"
stage="reading the PNG and exporting its original bytes"
"$codec" decode --image "$work/attachment.png" --output "$work/decoded.bin" >>"$work/check.log" 2>&1
"$codec" save-bytes --input "$work/decoded.bin" --output "$work/recovered.bin" >>"$work/check.log" 2>&1
cmp -s -- "$source_file" "$work/recovered.bin"
echo '[3/3] PNG and recovered file match byte for byte'
echo 'PASS - VisualData offline check, 7 bytes'
