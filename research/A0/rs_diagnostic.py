# Execute prior raster experiment with per-codeword error instrumentation.
from pathlib import Path
p=Path(__file__).with_name('test_payload_clean.py')
s=p.read_text(); s=s.replace('symbol_errors=sum(a!=b for a,b in zip(out,stream)),','symbol_errors=sum(a!=b for a,b in zip(out,stream)),block_errors=[sum(a!=b for a,b in zip(out[i::j],stream[i::j])) for i in range(j)],')
exec(compile(s,str(p),'exec'))
