from pathlib import Path
s=Path(__file__).with_name('color_replace48.py').read_text()
s=s.replace('er=np.argsort(q,kind=\'stable\')[:n].tolist();', 'er=[int(i) for i in np.argsort(q,kind=\'stable\') if changed[i]==c[i]][:n]; assert len(er)==n;')
exec(compile(s,'color_disjoint48','exec'))
