"""Portable project paths and optional local port isolation; no credentials are printed."""
from pathlib import Path
import os
ROOT=Path(__file__).resolve().parents[1]
def settings():
    path=Path(os.environ.get('CINEMA_ENV_FILE',str(ROOT/'.env')))
    values={}
    if path.exists():
        for line in path.read_text(encoding='utf-8-sig').splitlines():
            if line.strip() and not line.lstrip().startswith('#') and '=' in line:
                key,value=line.split('=',1);values[key.strip()]=value.strip()
    return values
def port(number):
    offset=int(os.environ.get('CINEMA_PORT_OFFSET',settings().get('CINEMA_PORT_OFFSET','0')))
    result=int(number)+offset
    if not 1<=result<=65535:raise ValueError('port offset outside valid range')
    return result
