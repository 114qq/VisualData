from pathlib import Path
s=Path(__file__).with_name('color_pair48.py').read_text()
s=s.replace("itertools.combinations(ranked,2)","itertools.combinations(ranked,3)")
exec(compile(s,'color_triple48','exec'))
