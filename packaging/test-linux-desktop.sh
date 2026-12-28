#!/usr/bin/env bash
# Feed this script to bash in a fresh, offline container with read-only /input.
set -euo pipefail
export PATH=/usr/bin:/bin
unset PYTHONHOME PYTHONPATH VDCODE_PYTHON
for binary in python python3 pip pip3; do
    if command -v "$binary"; then echo "Expected a runtime without $binary" >&2; exit 1; fi
done
cat /etc/os-release
echo "PASS: no external Python or pip on PATH"
export HOME
HOME=$(mktemp -d)
name=VisualData-0.1-linux-x86_64
(cd /input && sha256sum -c "$name.tar.gz.sha256")
tar -xzf "/input/$name.tar.gz" -C "$HOME"
cd "$HOME/$name"
cat COMMIT.txt
sha256sum -c --quiet SHA256SUMS
echo "PASS: extracted package checksums"
test -x ./codec/vdcode-codec
test -s ./VisualData.pck
test -x ./VisualData.x86_64
run_app() {
    local log=$1
    shift
    timeout 180s "$@" 2>&1 | tee "$HOME/$log"
    if grep -E 'ERROR:|FAIL:' "$HOME/$log"; then exit 1; fi
}
run_app startup ./VisualData.x86_64 --headless --quit-after 6
echo "PASS: release app started"
./codec/vdcode-codec decode --image samples/binary.bin.png --output "$HOME/recovered.bin"
cmp samples/binary.bin "$HOME/recovered.bin"
echo "PASS: packaged sample bytes"
# Exercise the same executable under a separate QA startup scene.
mkdir "$HOME/qa"
cp VisualData.x86_64 "$HOME/qa/"
cp /input/QA.pck "$HOME/qa/VisualData.pck"
app=./VisualData.x86_64
ln -s "$PWD/codec" "$HOME/qa/codec-present"
cd "$HOME/qa"
run_app missing "$app" --headless --quit-after 500 -- --missing-codec
grep -Fq 'missing codec repair message and no Python fallback' "$HOME/missing"
grep -Fq 'Export acceptance failures: 0' "$HOME/missing"
mv codec-present codec
run_app acceptance "$app" --headless --quit-after 12000
for expected in 'install-relative Linux codec path' 'Product workflow failures: 0' 'Export acceptance failures: 0' \
                'oversized.bin invalid input clears' 'existing destination refused and unchanged'; do
    grep -Fq "$expected" "$HOME/acceptance"
done
for sample in empty.bin binary.bin utf8.txt maximum.bin; do
    grep -Fq "$sample exported file matches input including its exact length" "$HOME/acceptance"
done
echo "PASS: Linux offline desktop acceptance"
