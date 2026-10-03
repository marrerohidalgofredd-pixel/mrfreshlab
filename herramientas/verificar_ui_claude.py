"""Verify the pinned Claude delivery without changing either branch's UI files."""
import hashlib
import json
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from unittest.mock import patch
from urllib.request import urlopen

REPO = Path(__file__).resolve().parents[1]
REV = 'fb6616b8b4484f34f1db4116628498ee3dab9a92'
sys.path.insert(0, str(REPO / 'producto'))
from server_v031 import make_server
from ui_routes import ASSETS


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--revision', default=REV)
    args = parser.parse_args()
    revision = subprocess.check_output(['git', '-c', f'safe.directory={REPO.as_posix()}',
                                       '-C', str(REPO), 'rev-parse', '--verify', args.revision + '^{commit}'], text=True).strip()
    report = {'revision': revision, 'ui_files_modified': False, 'network_workers': False}
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        for name in [f'ui_v040/{name}' for name in ASSETS] + ['tests_ui_v040/test_ui_v040.py']:
            data = subprocess.check_output(['git', '-c', f'safe.directory={REPO.as_posix()}',
                                           '-C', str(REPO), 'show', f'{revision}:producto/{name}'])
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        result = subprocess.run([sys.executable, '-X', 'utf8', '-m', 'unittest', 'discover',
                                 '-s', 'tests_ui_v040', '-v'], cwd=root, capture_output=True, text=True, encoding='utf-8')
        report['claude_tests'] = {'returncode': result.returncode, 'output': result.stdout + result.stderr}
        with patch('ui_routes.UI_ROOT', root / 'ui_v040'):
            server = make_server(0, root / 'data/memory.db', input_dir=root / 'inputs')
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base = f'http://127.0.0.1:{server.server_port}'
                checks = {}
                for route, name in [('/estado', 'estado.html')] + [('/' + n, n) for n in ASSETS]:
                    with urlopen(base + route) as response:
                        actual = response.read()
                    assert actual == (root / 'ui_v040' / name).read_bytes()
                    checks[route] = hashlib.sha256(actual).hexdigest()
                report['exact_assets_served'] = checks
                report['api_shapes'] = {}
                for route in ('system', 'research', 'finzon'):
                    with urlopen(base + '/api/' + route) as response:
                        value = json.load(response)
                    report['api_shapes'][route] = sorted(value)
                    if route == 'system':
                        assert value['live_orders_enabled'] is False
            finally:
                server.shutdown()
                server.server_close()
                thread.join()
    output = REPO / f'estudios/revision-ui/VERIFICACION_{revision[:12]}.json'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return result.returncode


if __name__ == '__main__':
    raise SystemExit(main())
