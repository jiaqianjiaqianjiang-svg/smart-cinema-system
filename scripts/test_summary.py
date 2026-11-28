"""Read actual Surefire results; this is a report, not a replacement for Maven's exit code."""
from pathlib import Path
import xml.etree.ElementTree as ET,json,os
ROOT=Path(__file__).resolve().parents[1]
rows=[]
for file in sorted((ROOT/'backend').glob('*/target/surefire-reports/TEST-*.xml')):
    a=ET.parse(file).getroot().attrib;rows.append({'suite':a['name'],**{k:int(a[k]) for k in ['tests','failures','errors','skipped']}})
if not rows:raise SystemExit('No actual Surefire reports found')
report={'suites':rows,'totals':{k:sum(r[k] for r in rows) for k in ['tests','failures','errors','skipped']}}
print(json.dumps(report,ensure_ascii=True,indent=2))
if os.environ.get('GITHUB_STEP_SUMMARY'):
    with open(os.environ['GITHUB_STEP_SUMMARY'],'a',encoding='utf-8') as stream:
        stream.write('## Actual JUnit results\n\n'+str(report['totals'])+'\n\nH2/Curator/HTTP simulation tests; not a real MySQL deployment test.\n')
raise SystemExit(bool(report['totals']['failures'] or report['totals']['errors']))
