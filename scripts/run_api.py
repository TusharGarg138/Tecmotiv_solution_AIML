import argparse
import json
import socket
import sys
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def existing_api_status(port):
    try:
        with urlopen(f'http://127.0.0.1:{port}/health', timeout=2) as response:
            payload = json.loads(response.read().decode('utf-8'))
            return response.status == 200 and payload.get('status') in {
                'ok',
                'model_not_loaded',
            }
    except (OSError, URLError, ValueError, json.JSONDecodeError):
        return False


def port_is_open(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as connection:
        return connection.connect_ex(('127.0.0.1', port)) == 0


def main():
    parser = argparse.ArgumentParser(description='Run the IMDX API and browser UI.')
    parser.add_argument('--host', default='0.0.0.0')
    parser.add_argument('--port', type=int, default=8000)
    args = parser.parse_args()

    if port_is_open(args.port):
        if existing_api_status(args.port):
            print(f'IMDX API is already running at http://127.0.0.1:{args.port}/')
            return
        raise SystemExit(
            f'Port {args.port} is already in use by another service. '
            f'Choose another port, for example: make api PORT={args.port + 1}'
        )

    import uvicorn

    uvicorn.run('api.main:app', host=args.host, port=args.port)


if __name__ == '__main__':
    main()
