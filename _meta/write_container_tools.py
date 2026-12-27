"""Render the existing Docker, Compose, Networks and containerd chapters once."""
from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parents[1]
PARENT=ROOT/'DevOps/Контейнеризация и оркестрация'
GROUPS={'D':'1. Инструменты контейнеризации/1. Docker','C':'1. Инструменты контейнеризации/2. Docker Compose','N':'1. Инструменты контейнеризации/3. Docker Networks','R':'1. Инструменты контейнеризации/5. containerd и CRI','F':'0. Фундаментальные концепции контейнеризации'}
FILES={prefix+str(int(p.name.split('.',1)[0])):p for prefix,folder in GROUPS.items() for p in (PARENT/folder).glob('*.md')}
NOTES={}
def add(key,body,questions,summary,terms,related):
    assert key in FILES and key not in NOTES,key
    NOTES[key]=(body.strip(),questions,summary,terms,related)
APP=r'''import json
import os
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

def backend_status():
    host = os.environ.get("REDIS_HOST")
    if not host:
        return "standalone"
    with socket.create_connection((host, 6379), timeout=2) as conn:
        conn.sendall(b"*1\r\n$4\r\nPING\r\n")
        with conn.makefile("rb") as stream:
            if stream.readline(64) != b"+PONG\r\n":
                raise RuntimeError("unexpected Redis response")
    return "redis-pong"

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/ready"):
            self.send_error(404)
            return
        try:
            data = {"status": "ok", "backend": backend_status()}
            status = 200
        except (OSError, RuntimeError):
            data = {"status": "unavailable"}
            status = 503
        payload = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
'''
DOCKERFILE='''# syntax=docker/dockerfile:1
FROM python:3.13-alpine
WORKDIR /app
COPY --chown=10001:10001 app.py /app/app.py
USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["python", "-u", "/app/app.py"]
'''
COMPOSE='''name: kb-stack
services:
  api:
    build:
      context: .
    image: kb-api:demo
    environment:
      REDIS_HOST: cache
    ports:
      - "127.0.0.1:${API_PORT:-8080}:8080"
    networks:
      - edge
      - backend
    depends_on:
      cache:
        condition: service_healthy
    init: true
    restart: unless-stopped
    read_only: true
    cap_drop: [ALL]
    security_opt:
      - no-new-privileges:true
    mem_limit: 128m
    cpus: 0.5
    pids_limit: 64
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/ready', timeout=2).read()"]
      interval: 10s
      timeout: 3s
      retries: 3
      start_period: 5s
    logging:
      driver: local
      options:
        max-size: "10m"
        max-file: "3"
  cache:
    image: redis:7.4-alpine
    user: redis
    command: ["redis-server", "--appendonly", "yes", "--save", ""]
    volumes:
      - cache-data:/data
    networks:
      - backend
    restart: unless-stopped
    read_only: true
    cap_drop: [ALL]
    security_opt:
      - no-new-privileges:true
    mem_limit: 128m
    pids_limit: 64
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 2s
      retries: 5
    logging:
      driver: local
networks:
  edge: {}
  backend:
    internal: true
volumes:
  cache-data: {}
'''

def expand(text):
    text=text.replace('@@APP@@',APP.rstrip()).replace('@@DOCKERFILE@@',DOCKERFILE.rstrip()).replace('@@COMPOSE@@',COMPOSE.rstrip())
    def link(m):
        key,anchor,label=m.groups();p=FILES[key]
        return '[[Synced/'+p.relative_to(ROOT).as_posix()+(anchor or '')+'|'+label+']]'
    return re.sub(r'\[\[([DCNRF]\d+)(#[^|\]]+)?\|([^\]]+)\]\]',link,text)
def render(key):
    body,questions,summary,terms,related=NOTES[key]
    lines=['# '+FILES[key].stem,'',body,'','---','','## Вопросы для самопроверки','']
    lines += [f'{i}. {q}' for i,q in enumerate(questions.strip().splitlines(),1)]
    lines += ['','---','','## Итоги — что было разобрано','']+['- '+s for s in summary.split('|')]
    lines += ['','---','','## Связанные заметки','']
    for target in related.split():
        lines += ['- [['+target+'|'+FILES[target].stem.split('. ',1)[1]+']]']
    lines += ['','---','','## Глоссарий','']
    for term in terms.strip().splitlines():
        title,definition=term.split('::',1);lines+=['### '+title,'',definition,'']
    tags={'D':'#docker #containers #devops','C':'#docker-compose #deployment #devops','N':'#docker #networking #devops','R':'#containerd #cri #runtime #devops'}
    lines += ['---','',tags[key[0]],'']
    return expand('\n'.join(lines))
def main():
    from container_notes_docker import populate as docker
    from container_notes_compose import populate as compose
    from container_notes_networks import populate as networks
    from container_notes_runtime import populate as runtime
    for populate in [docker,compose,networks,runtime]:populate(add)
    targets={key:p for key,p in FILES.items() if key[0]!='F'}
    assert set(NOTES)==set(targets) and len(targets)==37
    report=ROOT/'_meta/changes/container-tools-2026-12-28.json'
    assert not report.exists(),'Already rendered; edit notes instead of overwriting them'
    old={p:p.read_bytes() for p in targets.values()}
    assert all(not b.strip() for b in old.values()),'Refusing to overwrite user-written notes'
    others={p:hashlib.sha256(p.read_bytes()).hexdigest() for top in ['DevOps','Frontend','Backend','Git'] for p in (ROOT/top).rglob('*.md') if p not in old}
    output={targets[k]:render(k) for k in targets}
    for p,t in output.items():
        assert '@@' not in t
        assert len(re.findall(r'^```',t,re.M))%2==0,p
        for raw in re.findall(r'(?<!!)\[\[([^\]\n]+)\]\]',t):
            target,_,alias=raw.partition('|');name,mark,anchor=target.partition('#');f=ROOT.parent/name
            assert f.is_file() and name.endswith('.md') and alias,(p,raw)
            if mark:
                text=output.get(f,f.read_text(encoding='utf-8-sig'))
                headings=[re.sub(r'^#{1,6}\s+','',l).strip() for l in text.splitlines() if re.match(r'^#{1,6}\s',l)]
                assert headings.count(anchor)==1,(p,raw)
    backup=ROOT/'.tools/container-tools-original'
    for p,b in old.items():
        target=backup/p.relative_to(PARENT);assert not target.exists();target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
    assert all(p.read_bytes()==b for p,b in old.items())
    for p,text in output.items():p.write_text(text.rstrip()+'\n',encoding='utf-8')
    assert all(hashlib.sha256(p.read_bytes()).hexdigest()==h for p,h in others.items())
    record={'notes':{str(p.relative_to(ROOT)):{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in output},'runtime_commands_executed':False,
            'date':'2026-12-28','sources':['https://docs.docker.com/engine/install/ubuntu/','https://docs.docker.com/engine/storage/containerd/','https://docs.docker.com/engine/security/protect-access/','https://docs.docker.com/engine/logging/configure/','https://docs.docker.com/reference/compose-file/','https://docs.docker.com/compose/how-tos/startup-order/','https://docs.docker.com/compose/how-tos/environment-variables/envvars-precedence/','https://docs.docker.com/compose/how-tos/production/','https://docs.docker.com/engine/network/','https://docs.docker.com/engine/network/packet-filtering-firewalls/','https://docs.docker.com/engine/network/port-publishing/','https://github.com/containerd/containerd/blob/main/docs/cri/config.md']}
    report.parent.mkdir(parents=True,exist_ok=True);report.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Written notes:',len(output),'Bytes:',sum(p.stat().st_size for p in output))
if __name__=='__main__':main()
