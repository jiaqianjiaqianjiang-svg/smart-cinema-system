"""Print source-delivery allowlist; does not create an archive or modify runtime files."""
from pathlib import Path
import json
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

root = Path(__file__).resolve().parents[1]
allowed_suffixes = {'.java', '.xml', '.yml', '.yaml', '.sql', '.py', '.md', '.json', '.png', '.log', '.example', '.txt', '.imports'}
files = []
for path in root.rglob('*'):
    rel = path.relative_to(root)
    if not path.is_file() or any(p in {'target', '.git', '_local_tools', '__pycache__', '.scratch', '.idea', '.vscode', '.m2', '_shared_packages'} for p in rel.parts):
        continue
    if path.suffix in {'.jar','.zip','.pem','.key','.pfx','.p12'}:continue
    if path.name == '.env' or path.name.startswith('.env.') and path.name != '.env.example':
        continue
    if path.name.startswith('preflight-backup-') and path.suffix == '.json':
        continue  # New raw backup reports contain private paths; retain only reviewed public exports.
    if path.suffix == '.log' and rel.parts[:2] != ('docs', 'evidence'):
        continue
    if path.suffix in allowed_suffixes or path.name in {'.gitignore', '.gitattributes', '.dockerignore', 'Dockerfile.app', 'Dockerfile.sentinel'}:
        files.append(rel.as_posix())
print(json.dumps({'policy':'source-only; private .env and build/tools excluded; evidence retained', 'files':sorted(files)}, ensure_ascii=False, indent=2))
