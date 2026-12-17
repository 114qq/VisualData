from pathlib import Path
p=Path(__file__).with_name('multistart48.py')
s=p.read_text().replace('94006','94007').replace('96000','98000').replace('97000','99000')
exec(compile(s,str(p),'exec'))
