"""Selective proxy curriculum expansion; no manual navigation pages."""
from pathlib import Path
import hashlib
import json
import re
import sqlite3

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'DevOps/Балансировка, проксирование и веб-сервера'
REPORT=ROOT/'_meta/changes/proxies-2026-12-27.json'
def sha(data):return hashlib.sha256(data).hexdigest()
def safe(path):
    path=path.resolve()
    assert path.is_relative_to(ROOT) and path!=ROOT,path
    return path
def topics(folder,lines,start=1):
    return [BASE/folder/f'{i}. {title.strip()}.md' for i,title in enumerate(lines.strip().splitlines(),start)]

hap_folder='2. Специализированные балансировщики нагрузки L4, L7/1. HAProxy'
env_folder='3. Облачно-нативные и динамические прокси/2. Envoy Proxy'
hap=topics(hap_folder, '''
Архитектура
Установка и базовая настройка
Конфигурация
Frontends, Backends, Listeners и обработка соединений
Режимы работы
ACL
Алгоритмы балансировки, веса и выбор backend
Health Checks и обнаружение недоступных серверов
TLS Termination, Passthrough и шифрование до backend
Stick Tables, Persistence и отслеживание клиентов
Timeouts, Retries, Redispatch и очереди соединений
Лимиты соединений, Rate Limiting и защита сервиса
HAProxy Stats
Runtime API и динамическое администрирование
Проверка конфигурации, Reload и Drain серверов
Отказоустойчивость самого HAProxy
Производительность и управление ресурсами
Логирование, метрики и Troubleshooting
Обновления и production-архитектуры
''')
env=topics(env_folder, '''
Архитектура
Установка и минимальная рабочая конфигурация
Bootstrap, Static Resources и Dynamic Resources
Listeners, Filter Chains и Network Filters
Clusters, Endpoints и Service Discovery
xDS API
HTTP Connection Manager, Routes и HTTP Filters
Балансировка, Health Checking и Outlier Detection
Timeouts, Retries, Circuit Breaking и gRPC
TLS, mTLS, сертификаты и SDS
RBAC, JWT и External Authorization
Rate Limiting, Overload Manager и защита ресурсов
Admin Interface и диагностика конфигурации
Access Logs, метрики и Tracing
Connection Pools, HTTP-протоколы и производительность
Интеграция с Kubernetes и Service Mesh
Drain, Hot Restart и обновления
Production-развёртывание и границы Control Plane
''')
added=topics('0. Теория и фундаментальные концепции','''
Forwarded, X-Forwarded-For и границы доверия к заголовкам
Бюджет таймаутов, повторные запросы и идемпотентность
DNS, Service Discovery и обновление адресов backend
PROXY Protocol и передача адреса клиента на L4
''',10)
added+=topics('4. Прямые прокси-серверы (Forward Proxy)/1. Squid','''
Родительские прокси, cache_peer и иерархии
CONNECT, явный прокси и автоматическая настройка клиентов
Лимиты, Delay Pools и управление ресурсами
Обслуживание, обновления и совместимость версий
Production-конфигурация и защита от Open Proxy
''',8)
added+=topics('6. Эксплуатация и Troubleshooting','''
Проверка конфигурации, тестирование маршрутов и безопасный rollout
Контроль сертификатов, обновление TLS и проверка цепочек
Graceful Reload, Connection Draining и проверка переключения
''',6)

def main():
    assert not REPORT.exists(),'Already applied; inspect saved migration map'
    old={p:p.read_bytes() for p in BASE.rglob('*.md')}
    assert len(old)==140,'Input changed; inspect first'
    all_original={p:sha(p.read_bytes()) for area in ['Backend','DevOps','Frontend','Git'] for p in (ROOT/area).rglob('*.md')}
    mapping={}
    for folder,targets,indices in [(hap_folder,hap,{1:1,2:3,3:6,4:10,5:5,6:13,7:16}),
                                    (env_folder,env,{1:1,2:6,3:9,4:16})]:
        for src in (BASE/folder).glob('*.md'):
            mapping[src]=targets[indices[int(src.name.split('.',1)[0])]-1]
    assert len(set(mapping.values()))==len(mapping)
    destinations={*hap,*env,*added}
    for path in destinations:
        safe(path)
        assert len(str(path.resolve()))<255,path
        assert not path.exists() or path in old,path
    backup=ROOT/'.tools/proxy-structure-original'
    for path,data in old.items():
        target=safe(backup/path.relative_to(BASE))
        assert not target.exists(),target
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
    previous=json.loads((ROOT/'graphify-out/link-issues.json').read_text(encoding='utf-8'))['links']
    db=sqlite3.connect(ROOT/'graphify-out/navigation.sqlite')
    incoming=list(db.execute('select source,raw,target from links'))
    db.close()
    assert all(p.read_bytes()==data for p,data in old.items())
    content={dst:old[src] for src,dst in mapping.items()}
    for dst in destinations:
        dst.parent.mkdir(parents=True,exist_ok=True)
        data=content.get(dst,b'')
        if not dst.exists() or dst.read_bytes()!=data:dst.write_bytes(data)
    for src,dst in mapping.items():
        if src not in destinations:safe(src).unlink()
    canonical={'Synced/'+src.relative_to(ROOT).as_posix():'Synced/'+dst.relative_to(ROOT).as_posix() for src,dst in mapping.items() if src!=dst}
    sources={}
    for source,raw,target in incoming:
        if target not in canonical:continue
        path=safe(ROOT.parent/canonical.get(source,source))
        text=sources.get(path,path.read_bytes().decode('utf-8'))
        before,sep,alias=raw.partition('|')
        _,mark,anchor=before.strip().partition('#')
        new=canonical[target]+('#'+anchor if mark else '')+(sep+alias if sep else '|'+Path(canonical[target]).stem)
        sources[path]=text.replace('[['+raw+']]', '[['+new+']]')
    for path,text in sources.items():path.write_bytes(text.encode('utf-8'))
    assert all(dst.read_bytes()==old[src] for src,dst in mapping.items())
    preserved=[p for p in old if p not in mapping or mapping[p]==p]
    assert all(p.is_file() and p.read_bytes()==old[p] for p in preserved)
    allowed=set(old)|destinations|set(sources)
    assert all(p.is_file() and sha(p.read_bytes())==digest for p,digest in all_original.items() if p not in allowed)
    for directory in [BASE,*[p for p in BASE.rglob('*') if p.is_dir()]]:
        numbers=[int(m[1]) for p in directory.iterdir() if (m:=re.match(r'^(\d+)\.',p.name))]
        assert len(numbers)==len(set(numbers)),directory
    assert not any('План' in p.name for p in destinations)
    report={'original_files':len(old),'final_files':len(list(BASE.rglob('*.md'))),'new_topics':len(destinations)-len(mapping),
            'original_files_unchanged_in_place':len(preserved),'moved_files':len(canonical),'mapping':canonical,
            'original_sha256':{'Synced/'+p.relative_to(ROOT).as_posix():sha(data) for p,data in old.items()},
            'updated_link_sources':[p.relative_to(ROOT).as_posix() for p in sources],
            'manual_navigation_pages_created':0,'previous_link_issues':previous,
            'scope':{'HAProxy':19,'Envoy Proxy':18,'Squid':12,'fundamentals_added':4,'operations_added':3},
            'official_references':['https://www.haproxy.com/documentation/haproxy-configuration-tutorials/','https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/arch_overview','https://www.squid-cache.org/Doc/config/']}
    REPORT.parent.mkdir(parents=True,exist_ok=True)
    REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ['mapping','original_sha256','previous_link_issues','official_references']},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
