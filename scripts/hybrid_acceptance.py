"""Verify a Docker consumer actually calls the host Java instance through Nacos."""
import argparse,json,time,urllib.request,urllib.error
from pathlib import Path
from runtime import port
from sanitize_evidence import sanitize

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    if args.output.exists():parser.error('Choose a new evidence filename; do not overwrite old results')
    client=urllib.request.build_opener(urllib.request.ProxyHandler({}));attempts=[];passed=False
    for attempt in range(60):
        try:
            with client.open(f'http://127.0.0.1:{port(8082)}/demo/instances',timeout=8) as r:instances=json.load(r)
            with client.open(f'http://127.0.0.1:{port(8082)}/demo/showtimes',timeout=10) as r:
                data=json.load(r);observed={'http':r.status,'instanceHeader':r.headers.get('X-Schedule-Instance'),'resultType':type(data).__name__,'instances':instances}
            attempts.append(observed)
            if observed['http']==200 and observed['instanceHeader']=='local-ide-demo' and len(instances)==1 and instances[0]['port']==port(8081):passed=True;break
        except (OSError,urllib.error.URLError,TimeoutError) as ex:attempts.append({'exception':type(ex).__name__})
        time.sleep(2)
    report={'status':'PASS' if passed else 'FAIL','environment':'Windows host Java17 schedule + Docker consumer/Nacos/MySQL; actual LoadBalanced HTTP response checked','hostPort':port(8081),'attempts':attempts,'recordedAt':time.strftime('%Y-%m-%d %H:%M:%S')}
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(sanitize(json.dumps(report,indent=2)),encoding='utf-8')
    print(report['status'],'actual container-to-host HTTP, X-Schedule-Instance=local-ide-demo' if passed else 'inspect host JVM/network and Nacos discovery');raise SystemExit(not passed)
