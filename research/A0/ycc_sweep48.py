from pathlib import Path
s=Path(__file__).with_name('confidence_ycc_mid48.py').read_text()
s=s.replace('95100,95104','95200,95202').replace('(28,32,36)','(33,34,35)')
a=s.index('  for mode,score,s in '); b=s.index('\n   er=',a)
s=s[:a]+"  for s in (0,8,12,16,20,24,28,32):\n   mode=s; score=bitmargin*(0.1+stability)"+s[b:]
exec(compile(s,'ycc_sweep48','exec'))
