"""Selective observability curriculum migration, without navigation pages."""
from pathlib import Path
import hashlib
import json
import re
import sqlite3

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'DevOps/Мониторинг, логирование и трассировка (Observability)'
REPORT=ROOT/'_meta/changes/observability-2026-12-27.json'
def sha(data):return hashlib.sha256(data).hexdigest()
def safe(path):
    path=path.resolve()
    assert path.is_relative_to(ROOT) and path!=ROOT,path
    return path
def topics(folder,start,text):
    return [BASE/folder/f'{i}. {title.strip()}.md' for i,title in enumerate(text.strip().splitlines(),start)]

def main():
    assert not REPORT.exists(),'Already applied; inspect migration map'
    original={p:p.read_bytes() for p in BASE.rglob('*.md')}
    assert len(original)==165,'Unexpected input; inspect first'
    before_corpus={p:sha(p.read_bytes()) for area in ['DevOps','Backend','Frontend','Git'] for p in (ROOT/area).rglob('*.md')}
    added=[]
    def add(folder,start,text):added.extend(topics(folder,start,text))
    add('0. Концепции и теория Observability',6,'''Корреляция метрик, логов и трассировок и Exemplars
Бюджет телеметрии, стоимость и контроль объёма данных''')
    add('1. Сбор и хранение метрик/3. Zabbix',14,'''High Availability Zabbix Server и сценарии отказа
Диагностика, очереди сбора и Troubleshooting''')
    add('1. Сбор и хранение метрик/4. Сборщики метрик',6,'''windows_exporter — метрики Windows
kube-state-metrics — состояние объектов Kubernetes''')
    incident='2. Управление инцидентами и алертинг'
    add(incident,4,'''Дежурства, Severity и эскалация инцидентов
Runbooks, Triage и координация реагирования
Postmortem, разбор причин и контроль улучшений
SLO, Error Budget и Multi-Window Burn Rate Alerts''')
    agents='3. Сбор, хранение и анализ логов/1. Агенты сбора и доставки логов'
    add(agents+'/1. Fluent Bit',4,'''Tail, Multiline, ротация и позиция чтения файлов
Parsers, Filters и обогащение метаданными Kubernetes
Filesystem Buffering, Backpressure и гарантии доставки
Outputs, TLS и управление секретами
Метрики агента, ресурсы и обновления''')
    add(agents+'/2. Fluentd',4,'''Buffer Chunks, Retry и восстановление доставки
Tags, Labels, маршрутизация и управление плагинами
Безопасность соединений и управление секретами
Мониторинг, масштабирование и обновления''')
    add(agents+'/3. Vector',5,'''Sources, файловые Checkpoints и ротация
Disk Buffers, Acknowledgements и End-to-End Delivery
TLS, аутентификация и секреты Sinks
Метрики, управление ресурсами и обновления''')
    add(agents+'/4. Filebeat',4,'''Filestream, Registry, Multiline и ротация
Processors, Modules и Ingest Pipelines
Queues, Backoff и поведение при отказе Outputs
TLS, аутентификация и управление секретами
Мониторинг, ресурсы и обновления''')
    add(agents+'/5. Grafana Alloy',5,'''Сбор метрик и Prometheus Pipelines
Приём OTLP и конвейеры трассировок
Clustering, распределение нагрузки и отказоустойчивость
Безопасность, секреты и доступ к компонентам
Мониторинг, ресурсы и обновления''')
    add(agents+'/6. Syslog и rsyslog',5,'''imfile, imjournal, парсинг и ротация источников
Диагностика, производительность и обновления rsyslog''')
    storage='3. Сбор, хранение и анализ логов/2. Хранение, индексация и поиск логов'
    add(storage+'/1. Elastic Stack (ELK)',9,'''Elasticsearch — Shards, Replicas и распределение данных
Data Streams, Index Templates и схемы событий
Query DSL, KQL и диагностика поисковых запросов
Snapshots, Restore и проверка восстановления
Обновление стека и совместимость компонентов
Logstash — Persistent Queues, Retry и Dead Letter Queue''')
    add(storage+'/2. Grafana Loki',8,'''Multi-Tenancy, аутентификация и защита API
Ring, WAL, репликация и восстановление Ingester
Лимиты, Query Performance и управление ресурсами
Compactor, удаление данных и контроль Retention
Обновления, защита данных и проверка восстановления''')
    add('4. Трассировка и APM/2. Jaeger',12,'''Обновления, совместимость хранилища и восстановление сервиса''')
    synthetic='6. Синтетический мониторинг и статус-страницы'
    kuma=topics(synthetic+'/1. Uptime Kuma',1,'''Назначение и архитектура Uptime Kuma
Установка, хранение данных и базовая настройка
HTTP, TCP, DNS и другие проверки доступности
Интервалы, таймауты и защита от ложных срабатываний
Уведомления, обслуживание и Maintenance Windows
Статус-страницы и доступ к ним
Безопасность, обновления и резервное копирование
Мониторинг самого сервиса и диагностика проверок''')
    added.extend(kuma)
    add(synthetic,3,'''Сценарные проверки и мониторинг пользовательских маршрутов''')
    mapping={}
    vm_old=BASE/'1. Сбор и хранение метрик/2. Victoria Metric'
    vm_new=BASE/'1. Сбор и хранение метрик/2. VictoriaMetrics'
    for src in vm_old.glob('*.md'):
        name=src.name
        if name.startswith('3.'):name='3. Single-Node и Cluster Architecture.md'
        if name.startswith('8.'):name='8. vmalert и Alerting Rules.md'
        mapping[src]=vm_new/name
    alert=BASE/incident/'1. Prometheus Alertmanager'
    mapping[BASE/incident/'2. Маршрутизация алертов (Routing).md']=alert/'3. Routing, Grouping и Receivers.md'
    mapping[BASE/incident/'3. Группировка, подавление и тишина.md']=alert/'4. Silences, Inhibition и Deduplication.md'
    mapping[BASE/incident/'4. Интеграция с каналами уведомлений.md']=BASE/incident/'2. Интеграция с каналами уведомлений.md'
    mapping[BASE/incident/'5. Best practices алертинга.md']=BASE/incident/'3. Best practices алертинга.md'
    visuals=BASE/'5. Визуализация и дашборды'
    mapping[visuals/'2. Переменные и шаблонизация в Grafana.md']=visuals/'1. Grafana/5. Variables, Transformations и Expressions.md'
    mapping[visuals/'4. Provisioning Grafana как код.md']=visuals/'1. Grafana/6. Provisioning и управление конфигурацией.md'
    mapping[visuals/'3. Annotations.md']=visuals/'1. Grafana/12. Annotations и контекст событий на дашбордах.md'
    mapping[BASE/synthetic/'1. Uptime Kuma.md']=kuma[0]
    otel=BASE/'4. Трассировка и APM/1. OpenTelemetry (OTel)'
    mapping[otel/'14. Безопасность и защита телеметри.md']=otel/'14. Безопасность и защита телеметрии.md'
    analysis=BASE/'3. Сбор, хранение и анализ логов/3. Анализ и визуализация логов'
    mapping[analysis/'3. Дашборды и визуализация лого.md']=analysis/'3. Дашборды и визуализация логов.md'
    assert all(p in original for p in mapping)
    merged=[src for src,dst in mapping.items() if dst in original and dst not in mapping]
    assert len(merged)==4 and all(original[src]==original[mapping[src]]==b'' for src in merged)
    assert len(added)==len(set(added))
    for dst in added:assert not dst.exists(),dst
    final={p:data for p,data in original.items() if p not in mapping}
    for src,dst in mapping.items():
        if dst in final:assert final[dst]==original[src]==b''
        else:final[dst]=original[src]
    for dst in added:final.setdefault(dst,b'')
    node=BASE/'1. Сбор и хранение метрик/4. Сборщики метрик/1. Node Exporter.md'
    assert 'Linux/Windows' in original[node].decode('utf-8')
    final[node]='(метрики ОС Linux; для Windows используется отдельный windows_exporter).'.encode('utf-8')
    original_path_limit=max(len(str(p.resolve())) for p in original)
    for dst in final:
        safe(dst)
        assert dst in original or len(str(dst.resolve()))<=max(280,original_path_limit),dst
        assert not dst.exists() or dst in original,dst
    backup=ROOT/'.tools/observability-structure-original'
    for p,data in original.items():
        target=safe(backup/p.relative_to(BASE));assert not target.exists()
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    old_issues=json.loads((ROOT/'graphify-out/link-issues.json').read_text(encoding='utf-8'))['links']
    db=sqlite3.connect(ROOT/'graphify-out/navigation.sqlite')
    incoming=list(db.execute('select source,raw,target from links'));db.close()
    assert all(p.read_bytes()==data for p,data in original.items())
    for dst,data in final.items():
        dst.parent.mkdir(parents=True,exist_ok=True)
        if not dst.exists() or dst.read_bytes()!=data:dst.write_bytes(data)
    for src in original:
        if src not in final:safe(src).unlink()
    for d in sorted((p for p in BASE.rglob('*') if p.is_dir()),key=lambda p:len(p.parts),reverse=True):
        safe(d)
        if not any(d.iterdir()):d.rmdir()
    canonical={'Synced/'+src.relative_to(ROOT).as_posix():'Synced/'+dst.relative_to(ROOT).as_posix() for src,dst in mapping.items()}
    changed_sources={}
    for source,raw,target in incoming:
        if target not in canonical:continue
        path=safe(ROOT.parent/canonical.get(source,source))
        text=changed_sources.get(path,path.read_bytes().decode('utf-8'))
        before,sep,alias=raw.partition('|');_,mark,anchor=before.strip().partition('#')
        new=canonical[target]+('#'+anchor if mark else '')+(sep+alias if sep else '|'+Path(canonical[target]).stem)
        changed_sources[path]=text.replace('[['+raw+']]', '[['+new+']]')
    for p,text in changed_sources.items():p.write_bytes(text.encode('utf-8'))
    assert all(p.read_bytes()==data for p,data in final.items())
    allowed=set(original)|set(final)|set(changed_sources)
    assert all(p.is_file() and sha(p.read_bytes())==digest for p,digest in before_corpus.items() if p not in allowed)
    for directory in [BASE,*[p for p in BASE.rglob('*') if p.is_dir()]]:
        prefixes=[int(m[1]) for p in directory.iterdir() if (m:=re.match(r'^(\d+)\.',p.name))]
        assert len(prefixes)==len(set(prefixes)),directory
    assert not any('План раздела' in p.name or 'План изучения' in p.name for p in final)
    report={'original_files':len(original),'final_files':len(final),'new_topics':len(set(added)-set(mapping.values())),
            'empty_duplicates_merged':len(merged),'mapping':canonical,
            'original_sha256':{'Synced/'+p.relative_to(ROOT).as_posix():sha(data) for p,data in original.items()},
            'intentional_content_correction':{'path':'Synced/'+node.relative_to(ROOT).as_posix(),'reason':'Node Exporter covers Linux host metrics; Windows has windows_exporter','sha256':sha(final[node])},
            'updated_link_sources':[p.relative_to(ROOT).as_posix() for p in changed_sources],
            'manual_navigation_pages_created':0,'previous_link_issues':old_issues,
            'official_references':['https://docs.victoriametrics.com/victoriametrics/vmalert/','https://prometheus.io/docs/guides/node-exporter/','https://docs.fluentbit.io/manual/data-pipeline/buffering','https://grafana.com/docs/loki/latest/operations/']}
    REPORT.parent.mkdir(parents=True,exist_ok=True)
    REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ['mapping','original_sha256','previous_link_issues','official_references','intentional_content_correction']},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
