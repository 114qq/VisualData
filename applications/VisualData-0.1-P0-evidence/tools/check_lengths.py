"""Exhaust the payload length range using one non-secret deterministic fixture per length."""
import csv, hashlib, os, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from decoder import decode_image
from make_vdcode import make_card

def sample(n):
    src = bytes((i * 37 + n) % 256 for i in range(n))
    h = hashlib.sha256(src).hexdigest()
    with tempfile.TemporaryDirectory(prefix="vd53-") as d:
        image = Path(d) / "card.png"
        try:
            make_card(src, image)
        except ValueError as e:
            if n == 3314 and "3313" in str(e) and not image.exists():
                return n, h, "", "rejected"
            return n,h,"","encode_error"
        recovered = decode_image(image)
        return n,h,hashlib.sha256(recovered).hexdigest(),"exact" if n<=3313 and src==recovered else "mismatch"

if __name__ == "__main__":
    start = time.monotonic()
    out = Path(sys.argv[1])
    jobs = [3314] + [k for i in range(1657) for k in (3313-i,i)]
    if sorted(jobs) != list(range(3315)): raise RuntimeError("length coverage")
    errors = 0
    with out.open('x',encoding='utf8',newline='') as f, ProcessPoolExecutor(5) as pool:
        rows=csv.writer(f,lineterminator="\n")
        rows.writerow(["length","source_sha256","recovered_sha256","outcome"])
        for i,r in enumerate(pool.map(sample,jobs,chunksize=3),1):
            rows.writerow(r)
            errors+=r[3] not in ("exact","rejected")
            if i%50==0 or i==3315:
                f.flush()
                print(i,errors,round(time.monotonic()-start,1),flush=True)
    sys.exit(1 if errors else 0)
