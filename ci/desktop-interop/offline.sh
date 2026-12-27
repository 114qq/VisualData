#!/usr/bin/env bash
# Invoked with bash -s in the read-only, network-disabled runtime.
set -euo pipefail
export PATH=/usr/bin:/bin
unset PYTHONHOME PYTHONPATH VDCODE_PYTHON
for command in python python3 pip pip3; do
    if command -v "$command"; then exit 1; fi
done
export HOME
HOME=$(mktemp -d)
name=VisualData-0.1-linux-x86_64
(cd /bundle && sha256sum -c "$name.tar.gz.sha256")
hash=$(sha256sum "/bundle/$name.tar.gz" | cut -d' ' -f1)
tar -xzf "/bundle/$name.tar.gz" -C "$HOME"
cd "$HOME/$name"
test "$(cat COMMIT.txt)" = "$2"
sha256sum --quiet -c SHA256SUMS
echo "No external Python, package SHA256 $hash"
check_app() {
    local log=/results/$1.log
    shift
    timeout 180s ./VisualData.x86_64 --headless "$@" 2>&1 | tee "$log"
    if grep -E 'ERROR:|FAIL:' "$log"; then exit 1; fi
}
check_app startup --quit-after 8
mv VisualData.pck Product.pck
cp /bundle/driver.pck VisualData.pck
check_app exchange --quit-after 12000 -- "$1" /incoming /results "$2" "$hash"
grep -Fq 'Exchange failures: 0' /results/exchange.log
grep -Fq "\"pck_sha256\": \"$(sha256sum Product.pck | cut -d' ' -f1)\"" /results/records.json
echo passed > /results/completed.txt
