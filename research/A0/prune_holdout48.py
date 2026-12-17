from pathlib import Path
s=Path(__file__).with_name('prune48.py').read_text()
s=s.replace("s=s[:s.index", "s=s.replace('(95300,95301)','(95700,95701)')\ns=s[:s.index")
exec(compile(s,'prune_holdout48','exec'))
