from pathlib import Path
s=Path(__file__).with_name('cross_rank48.py').read_text()
s=s.replace('samples.append((z,q))','samples.append((z,q,d))').replace('z,q=samples[0]; z2,q2=samples[1]','z,q,d=samples[0]; z2,q2,d2=samples[1]')
a=s.index('   for method in range(6):'); b=s.index("'''+s[b:]",a)
s=s[:a]+'''   order=np.argsort(d,axis=1); hard=order[:,0]; alt=order[:,1]
   gap=d[np.arange(len(d)),alt]-d[np.arange(len(d)),hard]
   cells=np.arange(len(d)); eligible=cells[np.any(((cells[:,None]*5+np.arange(5))//8)%75==b,axis=1)]
   ranked=eligible[np.argsort(gap[eligible],kind='stable')][:12]
   for cell in ranked:
    h=hard.copy(); h[cell]=alt[cell]; changed=np.packbits(bits5[h].ravel())[b::75]
    for n in (8,12,16,20):
     er=np.argsort(q,kind='stable')[:n].tolist(); errors=changed!=stream[b::75]; load=2*(int(errors.sum())-int(errors[er].sum()))+n
     try: ok=decode(changed.tobytes(),er)[:223]==f[b*223:(b+1)*223]
     except ValueError: ok=False
     assert load>32 or ok
     print(json.dumps([int(cell),n,int(errors.sum()),load,int(ok)]))
'''+s[b:]
exec(compile(s,'color_replace48','exec'))
