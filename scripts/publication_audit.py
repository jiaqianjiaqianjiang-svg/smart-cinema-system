"""Read-only public-content audit. Findings contain paths/categories, never matched credentials."""
from pathlib import Path
import argparse,subprocess,re,json,sys,io
ROOT=Path(__file__).resolve().parents[1]
RULES={'local-absolute-path':r'(?<![A-Za-z0-9_])[A-Za-z]:[\\/]',
       'github-token':r'(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,})',
       'private-key':r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
       'aws-access-key':r'\bAKIA[0-9A-Z]{16}\b'}
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def prohibited(name):
    p=Path(name)
    return p.name=='.env' or (p.name.startswith('.env.') and p.name!='.env.example') or any(part in {'target','.m2','_local_tools','_shared_packages','.idea','.vscode','node_modules','__pycache__'} for part in p.parts) or p.suffix in {'.jar','.zip','.key','.pem','.p12','.pfx'}
def run(history=False):
    findings=[];known=[]
    env=ROOT/'.env'
    if env.exists():
        for line in env.read_text(encoding='utf-8-sig').splitlines():
            if '=' in line and not line.startswith('#'):
                key,value=line.split('=',1)
                if value and any(x in key for x in ['PASSWORD','TOKEN','API_KEY']):known.append(value)
    def inspect(name,data):
        if prohibited(name.removeprefix("history:")):findings.append({'path':name,'category':'forbidden-file'})
        if b'\0' in data:return
        text=data.decode('utf-8',errors='replace')
        for category,pattern in RULES.items():
            if re.search(pattern,text):findings.append({'path':name,'category':category})
        if any(value in text for value in known):findings.append({'path':name,'category':'private-env-value'})
        for email in re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}',text):
            if not email.endswith(('@users.noreply.github.com','@example.com')):findings.append({'path':name,'category':'personal-email'});break
    names=[x for x in git('ls-files','-z').decode().split('\0') if x]
    for name in names:
        file=ROOT/name
        if file.exists() and file.is_file():inspect(name,file.read_bytes())
    objects=0
    if history:
        entries=[row.partition(' ') for row in git('rev-list','--objects','--all').decode().splitlines()]
        entries=[(sha,name) for sha,_,name in entries if name]
        process=subprocess.run(['git','cat-file','--batch'],cwd=ROOT,input=('\n'.join(sha for sha,_ in entries)+'\n').encode(),stdout=subprocess.PIPE,check=True)
        stream=io.BytesIO(process.stdout)
        for sha,name in entries:
            header=stream.readline().decode().split();data=stream.read(int(header[2]));stream.read(1)
            if header[1]=='blob':inspect('history:'+name,data);objects+=1

    return {'status':'PASS' if not findings else 'FAIL','trackedFiles':len(names),'historicalBlobsChecked':objects,'findings':findings,'scope':'automated text/path/credential exclusions; screenshot permissions also require human review'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--history',action='store_true');p.add_argument('--output',type=Path);a=p.parse_args();report=run(a.history)
    text=json.dumps(report,ensure_ascii=True,indent=2)
    if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(text,encoding='utf-8')
    print(text);sys.exit(report['status']!='PASS')
