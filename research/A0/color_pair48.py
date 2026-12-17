from pathlib import Path
s=Path(__file__).with_name('color_replace48.py').read_text()
s=s.replace('   for cell in ranked:', '   import itertools\n   pairs=sorted(itertools.combinations(ranked,2),key=lambda p:(sum(gap[list(p)]),tuple(p)))[:12]\n   for cell in pairs:')
s=s.replace('h[cell]=alt[cell]', 'h[list(cell)]=alt[list(cell)]').replace('int(cell),n','list(map(int,cell)),n')
s=s.replace("er=np.argsort(q,kind='stable')[:n].tolist();", "er=[int(i) for i in np.argsort(q,kind='stable') if changed[i]==c[i]][:n]; assert len(er)==n;")
exec(compile(s,'color_pair48','exec'))
