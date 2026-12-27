"""Static lecture audit plus isolated HTTP sample checks; never starts containers."""
from pathlib import Path
import ast,contextlib,hashlib,io,json,re,sqlite3,subprocess,threading,tomllib,urllib.error,urllib.request
from unittest.mock import patch
from tree_sitter import Language,Parser
import tree_sitter_bash,yaml
import write_container_tools as content

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'.tools/container-tools-verification'

def blocks(text):
    return re.findall(r'^```([^\n]*)\n(.*?)^```\s*$',text,re.M|re.S)

def check_app(code):
    env={'__name__':'kb_sample'}
    exec(compile(code,'lecture-app.py','exec'),env)
    class Redis:
        def __init__(self,reply):self.reply=reply;self.sent=None
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def sendall(self,data):self.sent=data
        def makefile(self,mode):return io.BytesIO(self.reply)
    server=env['ThreadingHTTPServer'](('127.0.0.1',0),env['Handler'])
    server.daemon_threads=True
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    url='http://127.0.0.1:'+str(server.server_port)
    original_connect=env['socket'].create_connection
    def request(path):
        try:
            with urllib.request.urlopen(url+path,timeout=5) as response:return response.status,json.load(response)
        except urllib.error.HTTPError as error:
            if error.code==404:return 404,None
            return error.code,json.load(error)
    try:
        with patch.dict(env['os'].environ,{},clear=True):
            assert request('/ready')==(200,{'status':'ok','backend':'standalone'})
            assert request('/missing')[0]==404
        for reply,status in [(b'+PONG\r\n',200),(b'-ERR\r\n',503)]:
            redis=Redis(reply)
            def connect(address,*args,**kwargs):
                if address[1]==6379:
                    assert address[0]=='cache' and kwargs.get('timeout')==2
                    return redis
                return original_connect(address,*args,**kwargs)
            with patch.dict(env['os'].environ,{'REDIS_HOST':'cache'}),patch.object(env['socket'],'create_connection',connect):
                assert request('/ready')[0]==status
            assert redis.sent==b'*1\r\n$4\r\nPING\r\n'
        def unavailable(address,*args,**kwargs):
            if address[1]==6379:raise OSError('simulated unavailable dependency')
            return original_connect(address,*args,**kwargs)
        with patch.dict(env['os'].environ,{'REDIS_HOST':'cache'}),patch.object(env['socket'],'create_connection',unavailable):
            assert request('/ready')==(503,{'status':'unavailable'})
    finally:server.shutdown();server.server_close();thread.join(timeout=5)
    return ['HTTP standalone 200','HTTP missing 404','mock Redis PONG 200','mock Redis bad reply 503','mock Redis connection failure 503']

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    texts={k:p.read_text(encoding='utf-8') for k,p in content.FILES.items() if k[0]!='F'}
    assert len(texts)==37
    count={'notes':len(texts),'bash_blocks':0,'yaml_blocks':0,'toml_blocks':0,'json_blocks':0,'python_blocks':0,'dockerfile_blocks':0,'mermaid_structural_checks':0,'wikilinks':0,'heading_links':0,'words':0}
    parser=Parser(Language(tree_sitter_bash.language()))
    for key,text in texts.items():
        p=content.FILES[key];count['words']+=len(text.split())
        assert text.startswith('# '+p.stem+'\n') and '\ufffd' not in text,p
        sections=['## Вопросы для самопроверки','## Итоги — что было разобрано','## Связанные заметки','## Глоссарий']
        assert [text.index(s) for s in sections]==sorted(text.index(s) for s in sections),p
        assert all(text.count(s)==1 for s in sections),p
        assert len(re.findall(r'^```',text,re.M))%2==0,p
        assert re.search(r'\n---\n\n#[^\s#]',text),p
        for lang,code in blocks(text):
            if lang=='bash':
                tree=parser.parse(code.encode())
                assert not tree.root_node.has_error,(key,code)
                for py in re.findall(r"python3? - <<'PY'\n(.*?)\nPY(?:\n|$)",code,re.S):ast.parse(py)
                count['bash_blocks']+=1
            elif lang=='yaml':
                yaml.safe_load(code);count['yaml_blocks']+=1
            elif lang=='toml':
                tomllib.loads(code);count['toml_blocks']+=1
            elif lang=='json':
                json.loads(code);count['json_blocks']+=1
            elif lang=='python':
                ast.parse(code);count['python_blocks']+=1
            elif lang=='dockerfile':
                for line in code.splitlines():
                    if re.match(r'^(ENTRYPOINT|CMD)\s+\[',line):json.loads(line.split(' ',1)[1])
                count['dockerfile_blocks']+=1
            elif lang=='mermaid':
                assert code.startswith('flowchart') and all('"' in label for label in re.findall(r'\[[^\]]+\]',code)),key
                count['mermaid_structural_checks']+=1
        for raw in re.findall(r'\[\[([^\]\n]+)\]\]',text):
            target,sep,alias=raw.partition('|');name,mark,anchor=target.partition('#')
            assert sep and alias and name.startswith('Synced/') and name.endswith('.md'),(key,raw)
            target_file=ROOT.parent/name;assert target_file.is_file(),(key,raw)
            if mark:
                target_text=target_file.read_text(encoding='utf-8-sig')
                headings=[re.sub(r'^#{1,6}\s+','',line).strip() for line in target_text.splitlines() if re.match(r'^#{1,6}\s',line)]
                assert headings.count(anchor)==1,(key,raw)
                count['heading_links']+=1
            count['wikilinks']+=1
    # Verify the documented fixture is the same code, not a second hand-written variant.
    app=next(code for lang,code in blocks(texts['D5']) if lang=='python')
    dockerfile=next(code for lang,code in blocks(texts['D5']) if lang=='dockerfile')
    compose=next(code for lang,code in blocks(texts['C2']) if lang=='yaml')
    assert app.rstrip()==content.APP.rstrip() and dockerfile.rstrip()==content.DOCKERFILE.rstrip()
    assert compose.rstrip()==content.COMPOSE.rstrip()
    data=yaml.safe_load(compose)
    assert data['services']['api']['environment']['REDIS_HOST']=='cache'
    assert set(data['services']['api']['networks'])=={'edge','backend'}
    assert data['services']['cache']['networks']==['backend'] and 'ports' not in data['services']['cache']
    assert data['networks']['backend']['internal'] is True
    for filename,code in [('app.py',app),('Dockerfile',dockerfile),('compose.yaml',compose)]:
        (OUT/filename).write_text(code,encoding='utf-8')
    (OUT/'compose.resources.yaml').write_text(next(c for l,c in blocks(texts['C6']) if l=='yaml'),encoding='utf-8')
    (OUT/'compose.tools.yaml').write_text([c for l,c in blocks(texts['C6']) if l=='yaml'][1],encoding='utf-8')
    configs=OUT/'docker-config';configs.mkdir(exist_ok=True)
    docker=Path('C:/Program Files/Docker/Docker/resources/bin/docker.exe')
    checks=[]
    for files,extra in [(['compose.yaml'],[]),(['compose.yaml','compose.resources.yaml'],[]),(['compose.yaml','compose.tools.yaml'],['--profile','tools'])]:
        cmd=[str(docker),'--config',str(configs),'compose']
        for file in files:cmd+=['-f',str(OUT/file)]
        cmd+=extra+['config','--quiet']
        result=subprocess.run(cmd,cwd=OUT,capture_output=True,text=True,encoding='utf-8')
        assert result.returncode==0,(files,result.stdout,result.stderr)
        checks.append({'files':files,'result':'valid','stderr':result.stderr.strip()})
    count['compose_offline_config_checks']=checks
    count['app_behavior_checks']=check_app(app)
    count['containers_started']=False
    count['linux_commands_executed']=False
    count['mermaid_rendered']=False
    count['bytes']=sum(content.FILES[k].stat().st_size for k in texts)
    db=sqlite3.connect(ROOT/'graphify-out/navigation.sqlite')
    paths={'Synced/'+content.FILES[k].relative_to(ROOT).as_posix() for k in texts}
    indexed={p for p, in db.execute('select path from notes') if p in paths};assert indexed==paths
    bad=[row for row in db.execute("select source,line,raw,status from links where status!='ok'") if row[0] in paths]
    assert not bad,bad
    count['section_link_errors']=0
    report=ROOT/'_meta/changes/container-tools-2026-12-28-verification.json'
    report.write_text(json.dumps(count,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    manifest=ROOT/'_meta/changes/container-tools-2026-12-28.json'
    record=json.loads(manifest.read_text(encoding='utf-8'))
    record['notes']={content.FILES[k].relative_to(ROOT).as_posix():{'bytes':content.FILES[k].stat().st_size,'sha256':hashlib.sha256(content.FILES[k].read_bytes()).hexdigest()} for k in texts}
    record['sources']+= [url for url in [
        'https://kubernetes.io/docs/setup/production-environment/container-runtimes/',
        'https://github.com/opencontainers/runc/blob/main/README.md',
        'https://github.com/containerd/containerd/blob/main/docs/getting-started.md',
        'https://github.com/kubernetes-sigs/cri-tools/blob/master/docs/crictl.md',
        'https://github.com/containerd/containerd/blob/main/docs/hosts.md',
        'https://docs.docker.com/engine/network/drivers/ipvlan/',
        'https://docs.docker.com/engine/network/drivers/overlay/'
    ] if url not in record['sources']]
    manifest.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(count,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
