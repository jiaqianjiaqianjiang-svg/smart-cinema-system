"""Source-only member3 export. Explicit ownership allowlist; never archives the repository wholesale."""
from pathlib import Path,PurePosixPath
import posixpath
import argparse,hashlib,json,re,zipfile,xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
MODULES=('cinema-schedule-service','cinema-consumer-demo','cinema-coordinator')
SCRIPTS=('runtime.py','setup_env.py','compose.py','test_summary.py','run_local.py','smoke.py',
         'measure_sentinel.py','round2_acceptance.py','round3_acceptance.py','round3_restart_replay.py',
         'round3_nacos_orders.py','backup_round3.py','migrate_round3.py','sanitize_evidence.py','member3_acceptance.py')
DOCS=('api.md','architecture.md','business-rules.md','integration-contract.md','database-design.md',
      'database-migration.md','nacos.md','sentinel.md','zookeeper.md','seat-compatibility.md')
COMPOSE=('docker-compose.yml','compose.dual.yml','compose.mock.yml','compose.round3-mock.yml','compose.round3-nacos-mock.yml')
FORBIDDEN={'target','.git','.m2','.idea','.vscode','__pycache__','node_modules','_local_tools','_shared_packages','member2','member5'}

def digest(data):return hashlib.sha256(data).hexdigest()
def reject(name,data,known):
    p=PurePosixPath(name)
    if p.is_absolute() or '..' in p.parts or any(s in FORBIDDEN for s in p.parts):raise ValueError('Forbidden export path: '+name)
    if p.name=='.env' or (p.name.startswith('.env.') and p.name!='.env.example') or p.suffix in {'.jar','.zip','.pem','.key','.pfx','.png','.sql.gz'}:raise ValueError('Forbidden export file: '+name)
    content=data.decode('utf-8')
    patterns=(r'(?<![A-Za-z0-9_])[A-Za-z]:[\\/]',r'(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,})',r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',r'\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}')
    if any(re.search(pattern,content) for pattern in patterns) or any(value in content for value in known):raise ValueError('Privacy scan failed (value suppressed): '+name)

def export():
    files={};known=[]
    if (ROOT/'.env').exists():
        for line in (ROOT/'.env').read_text(encoding='utf-8-sig').splitlines():
            if '=' in line and not line.startswith('#'):
                key,value=line.split('=',1)
                if value and any(x in key for x in ('PASSWORD','TOKEN','SECRET')):known.append(value)
    def add(src,dst=None):
        source=ROOT/src;name=dst or src
        if not source.is_file():raise FileNotFoundError(src)
        data=source.read_bytes();reject(name,data,known);files[name]=data
    for module in MODULES:
        add('backend/'+module+'/pom.xml',module+'/pom.xml')
        for path in sorted((ROOT/'backend'/module/'src').rglob('*')):
            if path.is_file():add(path.relative_to(ROOT).as_posix(),path.relative_to(ROOT/'backend').as_posix())
    parent=(ROOT/'backend/pom.xml').read_text(encoding='utf-8')
    parent=re.sub(r'\s*<profile>\s*<id>team-handoff</id>.*?</profile>','',parent,flags=re.S)
    ET.fromstring(parent);files['pom.xml']=parent.encode()
    for script in SCRIPTS:add('scripts/'+script)
    for doc in DOCS:add('docs/'+doc)
    for path in sorted((ROOT/'docs/member3').glob('*')):
        if path.is_file():add(path.relative_to(ROOT).as_posix())
    # Only reviewed summaries from this round; no raw logs, screenshots, backups or peer handoffs.
    for path in sorted((ROOT/'docs/evidence/member3-final-20261129').glob('*.json')):
        add(path.relative_to(ROOT).as_posix())
    for src in ('database/init/01-schedule.sql','database/migrations/V3__stable_seats_lifecycle.sql',
                'database/migrations/V4__operation_results.sql','deploy/docker/Dockerfile.app','deploy/docker/Dockerfile.sentinel',
                '.env.example','.gitignore','.dockerignore','.gitattributes'):add(src)
    for name in COMPOSE:
        text=(ROOT/name).read_text(encoding='utf-8').replace('JAR_FILE: backend/','JAR_FILE: ')
        reject(name,text.encode(),known);files[name]=text.encode()
    files['README.md']=files.pop('docs/member3/standalone-readme.md')
    # Legacy technology notes use the public backend layout. Only export-copy paths are changed.
    for name in ('docs/'+doc for doc in DOCS):
        text=files[name].decode().replace('mvn -f backend/pom.xml','mvn').replace('backend/cinema-','cinema-')
        files[name]=text.encode()
    # Historical evidence omitted from this small personal package remains available in the public branch.
    for name in list(files):
        if not name.endswith('.md'):continue
        def link(match):
            target=match[1]
            if '://' in target or target.startswith('#'):return match[0]
            path,separator,anchor=target.partition('#');resolved=posixpath.normpath(posixpath.join(posixpath.dirname(name),path))
            if resolved in files or any(n.startswith(resolved.rstrip('/')+'/') for n in files):return match[0]
            public='https://github.com/jiaqianjiaqianjiang-svg/smart-cinema-system/blob/feat/jjq-schedule/'+resolved
            return ']('+public+('#'+anchor if separator else '')+')'
        files[name]=re.sub(r'\]\(([^)]+)\)',link,files[name].decode()).encode()
    for name,data in files.items():reject(name,data,known)
    manifest=''.join(digest(files[name])+'  '+name+'\n' for name in sorted(files))
    files['SHA256SUMS.txt']=manifest.encode()
    return files

def verify(path):
    with zipfile.ZipFile(path) as archive:
        names=archive.namelist()
        if len(names)!=len(set(names)) or any(not x.startswith('member3/') for x in names):raise ValueError('Invalid archive root/duplicate entry')
        files={x.removeprefix('member3/'):archive.read(x) for x in names}
        for name,data in files.items():reject(name,data,[])
        manifest=files.pop('SHA256SUMS.txt').decode().splitlines()
        expected={line.split('  ',1)[1]:line.split('  ',1)[0] for line in manifest}
        if set(expected)!=set(files) or any(expected[n]!=digest(data) for n,data in files.items()):raise ValueError('Manifest mismatch')
        return {'status':'PASS','files':len(names),'bytes':path.stat().st_size,'sha256':digest(path.read_bytes()),'peerSources':False,'compiledArtifacts':False}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--verify',type=Path);args=parser.parse_args()
    if args.verify:result=verify(args.verify)
    else:
        target=ROOT/'delivery/member3-team-handoff-v1.0.0.zip';target.parent.mkdir(exist_ok=True)
        if target.exists():parser.error('Archive exists; preserve the old delivery before choosing a new version')
        files=export()
        with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
            for name,data in sorted(files.items()):
                info=zipfile.ZipInfo('member3/'+name,date_time=(2026,11,29,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;archive.writestr(info,data)
        result=verify(target);target.with_suffix('.zip.sha256').write_text(result['sha256']+'  '+target.name+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
