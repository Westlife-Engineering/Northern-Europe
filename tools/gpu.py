#!/usr/bin/python3
"""Worktree-only Blender service. No shell, network, account home, or generic execution API."""
import json, os, re, socket, socketserver, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOCK = os.environ["FILM_SOCKET"]

class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        try:
            req = json.loads(self.rfile.readline(65536))
            cwd = Path(req['cwd']).resolve()
            cwd.relative_to(ROOT)
            env = os.environ.copy()
            env.pop("FILM_SOCKET", None)
            cmd, args = req["tool"], req["args"]
            if cmd == "nvidia-smi":
                for arg in args:
                    if not re.fullmatch(r"-L|--list-gpus|--query-gpu=[a-zA-Z0-9_.,]+|--format=csv(,(noheader|nounits))*",arg):
                        raise ValueError("nvidia-smi: only read-only GPU status queries allowed")
                argv = ["/usr/bin/nvidia-smi"] + args
            elif cmd == "render":
                gpu = req.get("gpu","")
                if gpu:
                    if not re.fullmatch(r"[0-9]|GPU-[a-fA-F0-9-]+",gpu):
                        raise ValueError("set one CUDA_VISIBLE_DEVICES per process")
                    env["CUDA_VISIBLE_DEVICES"] = gpu
                argv = [str(ROOT/".local/bin/render")] + args
            else:
                raise ValueError("unknown tool")
            p = subprocess.Popen(argv, cwd=str(cwd), env=env, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT,bufsize=0)
            try:
                while True:
                    data = p.stdout.read(16384)
                    if not data: break
                    self.wfile.write(data)
                code = p.wait()
            finally:
                if p.poll() is None: p.terminate()
        except Exception as ex:
            self.wfile.write((str(ex)+"\n").encode())
            code=1
        self.wfile.write(bytes([code % 256]))

class Server(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True

if __name__ == "__main__":
    if sys.argv[1:] == ["serve"]:
        os.umask(0o077)
        with Server(SOCK, Handler) as server: server.serve_forever()
    else:
        import signal
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
        with socket.socket(socket.AF_UNIX) as s:
            s.connect(SOCK)
            msg = dict(cwd=os.getcwd(),tool=sys.argv[1],args=sys.argv[2:],gpu=os.getenv("CUDA_VISIBLE_DEVICES",""))
            s.sendall((json.dumps(msg)+"\n").encode())
            tail=b""
            while True:
                buf=s.recv(16384)
                if not buf: break
                sys.stdout.buffer.write(tail+buf[:-1])
                sys.stdout.buffer.flush()
                tail=buf[-1:]
            sys.exit(tail[0] if tail else 1)
