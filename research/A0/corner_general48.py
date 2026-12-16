from pathlib import Path
s=Path(__file__).with_name('corner48.py').read_text()
s=s.replace('94005','94006').replace('(0,.25,.5,.75)','(.5,1.,1.5,2.)').replace('95000+case','96000+case+width*10+(100000 if mode=="YCC" else 0)').replace('(.5,.25,.125)','(1.,.5,.25,.125)')
exec(compile(s,'corner_general48','exec'))
