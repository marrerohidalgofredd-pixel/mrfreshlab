"""Single supported entry point for the development service towards v0.40."""
import argparse
import json
import sys
import webbrowser
from operacion import ROOT, InstanceLock


def main():
    parser = argparse.ArgumentParser(description='MRFRESHlab: arranque verificado PAPER_ONLY')
    parser.add_argument('--port',type=int,default=8809)
    parser.add_argument('--open',action='store_true')
    parser.add_argument('--workers',action='store_true',help='Habilitar cola e investigación histórica')
    parser.add_argument('--research-network',action='store_true',help='Habilitar consulta RSS')
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error('Puerto fuera de rango')
    from server_v031 import make_server
    try:
        with InstanceLock():
            # Reserve port before backup or opening any application database.
            # make_server receives the already bound socket to avoid a bind race.
            import socket
            with socket.socket() as reserved:
                if sys.platform == 'win32':
                    reserved.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
                reserved.bind(('127.0.0.1',args.port)); reserved.listen(5)
                # Development uses commits; full ZIP only at milestone acceptance.
                print('Desarrollo hacia v0.40; sin ZIP automático.',flush=True)
                server = make_server(args.port, workers=args.workers,
                                     research_network=args.research_network, bound_socket=reserved)
                try:
                    info = server.identity
                    (ROOT/'runtime'/'service.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
                    print(json.dumps(info,ensure_ascii=False),flush=True)
                    url=f'http://127.0.0.1:{server.server_port}/sistema'
                    print(f'Listo: {url}\nCtrl+C para detener de forma ordenada.',flush=True)
                    if args.open: webbrowser.open(url)
                    try: server.serve_forever()
                    except KeyboardInterrupt: pass
                finally:
                    server.server_close()
                    (ROOT/'runtime'/'service.json').unlink(missing_ok=True)
    except (OSError,RuntimeError,ValueError) as exc:
        print(f'No se inicia MRFRESHlab: {exc}',file=sys.stderr)
        return 1
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
