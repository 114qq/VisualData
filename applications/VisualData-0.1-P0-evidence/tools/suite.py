import hashlib,json,os,platform,re,sys,subprocess,time
from pathlib import Path
import cv2,numpy,PIL,PyInstaller
base=Path.cwd().parent
log=base/'logs'
godot,source=sys.argv[1:]
codecs={'python':sys.version.split()[0],'opencv':cv2.__version__,'numpy':numpy.__version__,'Pillow':PIL.__version__,'PyInstaller':PyInstaller.__version__}
env=dict(source=source,platform=platform.platform(),versions=codecs,archive_sha256=hashlib.sha256((base/'source.zip').read_bytes()).hexdigest(),godot=subprocess.check_output([godot,'--version'],text=True).strip(),tests=[])
def run(label,cmd,token=None):
    t=time.monotonic()
    try:
        proc=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=220)
        out=proc.stdout.decode('utf-8','replace')
        code=proc.returncode
    except subprocess.TimeoutExpired as e:
        out=(e.stdout or b'').decode('utf-8','replace')+'\nTimeout at 220 seconds\n'
        code=124
    for old,new in ((godot,'godot'),(sys.executable,'python'),(str(base),'<build>'),(os.environ['USERPROFILE'],'<home>')):
        out=out.replace(old,new).replace(old.replace('\\','/'),new)
    ok=not code and (not token or token in out) and not re.search(r"(^|\s)(SCRIPT ERROR|ERROR|FAIL):",out)
    if label=='test_focus_traversal':ok=ok and len(re.findall('^PASS:',out,re.M))==18
    if label=='test_focus_text_edit':ok=ok and len(re.findall('^PASS:',out,re.M))==5
    path=log/(label+'.txt')
    path.write_bytes(out.replace('\r\n','\n').encode('utf-8'))
    env['tests'].append(dict(command=['python' if x==sys.executable else 'godot' if x==godot else x for x in cmd],exit=code,log=path.name,passed=ok,expected=token,seconds=round(time.monotonic()-t,2),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    (log/'manifest.json').write_text(json.dumps(env,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(label,code,ok,round(time.monotonic()-t,1),flush=True)
for name in ('decoder','m001_prompt','m001_capacity','read_sampling','desktop_decode_state','codec_bridge'):
    run(name,[sys.executable,'-B','test_'+name+'.py'])
common=[godot,'--headless','--path','godot/VDCodePrompt']
run('import',common+['--editor','--import','--quit'])
run('launch',common+['--quit-after','4'])
for path in sorted(Path('godot/VDCodePrompt/tests').glob('test_*.gd')):
    expect={'test_focus_text_edit':'FocusTextEdit keyboard traversal: PASS','test_focus_traversal':'Focus traversal regression: PASS (18 assertions)'}.get(path.stem,'failures: 0')
    run(path.stem,common+['--script','res://tests/'+path.name],expect)
sys.exit(int(any(not t['passed'] for t in env['tests'])))
