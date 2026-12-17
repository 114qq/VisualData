from pathlib import Path
s=Path(__file__).with_name('flip_disjoint48.py').read_text()
s=s.replace("exec(compile(s,'flip_disjoint48','exec'))", "s=s.replace('bool(pools[b]),np.sort(q[b::75])[:20].mean()', 'np.sort(q[b::75])[:20].mean(),b')\nexec(compile(s,'flip_rank48','exec'))")
exec(compile(s,'flip_rank48_wrapper','exec'))
