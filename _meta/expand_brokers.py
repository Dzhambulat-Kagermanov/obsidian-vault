"""Selective one-time expansion; preserve sufficient existing broker branches."""
from pathlib import Path
import hashlib
import json
import re
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'DevOps/Брокеры сообщений'
REPORT = ROOT / '_meta/changes/brokers-2026-12-27.json'

def digest(data): return hashlib.sha256(data).hexdigest()
def safe(path):
    path=path.resolve()
    assert path.is_relative_to(ROOT) and path != ROOT, path
    return path
def create(path, data=b''):
    safe(path)
    assert not path.exists(), path
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(data)
def wiki(path, alias=None):
    assert path.is_file(),path
    return '[[Synced/'+path.relative_to(ROOT).as_posix()+'|'+(alias or path.stem)+']]'
def topics(folder,titles,start=1):
    return [BASE/folder/f'{i}. {t.strip()}.md' for i,t in enumerate(titles.strip().splitlines(),start) if t.strip()]

def main():
    assert not REPORT.exists(),'Migration already applied'
    old={p:p.read_bytes() for p in BASE.rglob('*.md')}
    assert len(old)==48,'Inspect changed input before running'
    corpus={p:digest(p.read_bytes()) for area in ['DevOps','Backend','Frontend','Git'] for p in (ROOT/area).rglob('*.md')}
    previous_issues=json.loads((ROOT/'graphify-out/link-issues.json').read_text(encoding='utf-8'))['links']
    old_alt=BASE/'3. Современные и легковесные альтернативы'
    new_alt=BASE/'3. Другие брокеры и альтернативы'
    nats=topics('3. Другие брокеры и альтернативы/1. NATS и JetStream','''
Назначение, архитектура и различия Core NATS и JetStream
Установка, конфигурация и NATS CLI
Subjects, Queue Groups и Request-Reply
JetStream Streams, Storage и Retention
Consumers, Acknowledgements и повторная доставка
Дедупликация, порядок и границы гарантий доставки
Кластеризация, репликация и поведение при отказах
Accounts, Users, NKeys, JWT и TLS
Лимиты, Slow Consumers и управление нагрузкой
Мониторинг и диагностика
Обслуживание и обновления
Резервное копирование, восстановление и production-топологии
''')
    pulsar=topics('3. Другие брокеры и альтернативы/2. Apache Pulsar','''
Архитектура Brokers, BookKeeper и Metadata Store
Развёртывание и базовая конфигурация
Tenants, Namespaces, Topics и партиции
Producers, Subscriptions и типы подписок
Acknowledgements, Redelivery, Retry и Dead Letter Topics
Порядок, дедупликация и транзакции
Retention, Backlog, Compaction и Tiered Storage
Репликация данных и восстановление BookKeeper
Geo-Replication и переключение между кластерами
Schemas, Pulsar IO и Pulsar Functions — обзор интеграций
Аутентификация, авторизация, TLS и изоляция арендаторов
Мониторинг, диагностика и настройка производительности
Обслуживание, обновления и совместимость клиентов
Защита данных, восстановление и production-топологии
''')
    mapping={old_alt/'1. NATS и NATS JetStream.md':nats[0],old_alt/'2. Apache Pulsar.md':pulsar[0],
             old_alt/'3. Использование БД как брокеров.md':new_alt/'3. Использование БД как брокеров.md'}
    additions=topics('0. Фундаментальные концепции','''
Идемпотентность, дубликаты и повторная обработка
Порядок сообщений, ключи и конкурентное потребление
Backpressure, перегрузка и ограничение потока
Transactional Outbox, Inbox и границы транзакций
Контракты сообщений, версии схем и совместимость
''',6)
    rabbit=BASE/'2. RabbitMQ/19. Обслуживание, Feature Flags и обновления RabbitMQ и Erlang.md'
    recovery=BASE/'5. Интеграция в DevOps-процессы/4. Защита данных и проверка восстановления брокеров.md'
    for path in [*nats,*pulsar,*additions,rabbit,recovery,*mapping.values()]:
        safe(path)
        assert not path.exists(),path
        assert len(str(path.resolve()))<255,path
    backup=ROOT/'.tools/brokers-structure-original'
    for path,data in old.items():create(backup/path.relative_to(BASE),data)
    db=sqlite3.connect(ROOT/'graphify-out/navigation.sqlite')
    incoming=list(db.execute('select source,raw,target from links'))
    db.close()
    assert all(p.read_bytes()==data for p,data in old.items())
    for path in [*nats,*pulsar,*additions,rabbit,recovery]:
        source=next((src for src,dst in mapping.items() if dst==path),None)
        create(path,old[source] if source else b'')
    db_old=old_alt/'3. Использование БД как брокеров.md'
    create(mapping[db_old],old[db_old])
    for src in mapping:safe(src).unlink()
    assert not any(old_alt.iterdir())
    safe(old_alt).rmdir()
    canonical={'Synced/'+src.relative_to(ROOT).as_posix():'Synced/'+dst.relative_to(ROOT).as_posix() for src,dst in mapping.items()}
    changed_sources={}
    for source,raw,target in incoming:
        if target not in canonical:continue
        path=safe(ROOT.parent/canonical.get(source,source))
        text=changed_sources.get(path,path.read_bytes().decode('utf-8'))
        before,sep,alias=raw.partition('|')
        _,mark,anchor=before.strip().partition('#')
        new=canonical[target]+('#'+anchor if mark else '')+(sep+alias if sep else '|'+Path(canonical[target]).stem)
        changed_sources[path]=text.replace('[['+raw+']]', '[['+new+']]')
    for path,text in changed_sources.items():path.write_bytes(text.encode('utf-8'))
    for files in [nats,pulsar]:
        title=files[0].parent.name.split('. ',1)[1]
        text='# План изучения: '+title+'\n\nНавигационная страница. Исходная подсказка сохранена в первой теме; остальные файлы — заготовки, а не готовые лекции. Конкретные версии и ограничения проверяются при написании.\n\n'
        text+='## Последовательность тем\n\n'+'\n'.join('- '+wiki(p) for p in files)+'\n'
        text+='\n## Границы раздела\n\nОбщие гарантии доставки, идемпотентность, Outbox и backpressure изучаются в фундаментальных концепциях; здесь разбирается их применение и ограничения конкретного брокера. Репликация сама по себе не заменяет резервное копирование и проверку восстановления.\n'
        create(files[0].parent/'0. План изучения.md',text.encode('utf-8'))
    lines=['# Брокеры сообщений — план раздела','','Точечное расширение от 27 декабря 2026 года. Существующий подробный план Kafka сохранён целиком. У RabbitMQ сохранены все 18 прежних тем и добавлена только тема обслуживания и обновлений. Общая безопасность, диагностика и прежние DevOps-темы сохранены.','','## Порядок изучения','','1. Фундаментальные концепции: модели обмена, гарантии, идемпотентность, порядок, нагрузка и контракт сообщений.','2. Выбранный брокер: архитектура, настройка, взаимодействие клиентов, отказоустойчивость и эксплуатация.','3. Общие вопросы безопасности, автоматизации, тестирования и восстановления.','','## Темы и переходы','']
    for folder in ['0. Фундаментальные концепции','1. Apache Kafka','2. RabbitMQ','5. Интеграция в DevOps-процессы']:
        lines+=['### '+folder,'']
        files=sorted((BASE/folder).glob('*.md'),key=lambda p:int(p.name.split('.',1)[0]))
        lines += ['- '+wiki(p) for p in files]+['']
    lines+=['### Другие брокеры и альтернативы','','- '+wiki(nats[0].parent/'0. План изучения.md'),'- '+wiki(pulsar[0].parent/'0. План изучения.md'),'- '+wiki(mapping[db_old]),'','### Общие безопасность и диагностика','']
    lines+=['- '+wiki(p) for p in sorted(BASE.glob('*.md'))]
    lines+=['','## Границы тем','','Новые файлы оставлены заготовками; имеющиеся подсказки не считаются завершёнными лекциями. NATS и Pulsar расширены из однофайловых обзоров. Название родительской ветви изменено, чтобы не характеризовать Pulsar как легковесный брокер.','','Общая тема защиты данных задаёт RPO/RTO, состав сохраняемых данных и проверку восстановления. Конкретные процедуры относятся к эксплуатационным темам брокеров. Полные разборы Redis Streams и PostgreSQL не дублируются в сравнительном обзоре использования БД как брокеров.','']
    # Confirm current database paths through the index, not obsolete names.
    db=sqlite3.connect(ROOT/'graphify-out/navigation.sqlite')
    for token in ['13. Streams, Consumer Groups и обработка очередей.md','1. Назначение и архитектура PostgreSQL.md']:
        matches=[Path(row[0]) for row in db.execute('select path from notes') if Path(row[0]).name==token]
        assert len(matches)==1,token
        lines.append('- '+wiki(ROOT.parent/matches[0]))
    db.close()
    create(BASE/'План раздела.md', ('\n'.join(lines)+'\n').encode('utf-8'))
    tree=['Брокеры сообщений/']
    def descend(folder,prefix=''):
        def order(p):return [(0,int(x)) if x.isdigit() else (1,x.casefold()) for x in re.split(r'(\d+)',p.name)]
        children=sorted(folder.iterdir(),key=order)
        for i,p in enumerate(children):
            last=i==len(children)-1
            tree.append(prefix+('└── ' if last else '├── ')+p.name+('/' if p.is_dir() else ''))
            if p.is_dir():descend(p,prefix+('    ' if last else '│   '))
    descend(BASE)
    create(ROOT/'_meta/Структура брокеров сообщений.md',('# Итоговая структура брокеров сообщений\n\n'+wiki(BASE/'План раздела.md')+'\n\nПолное дерево после точечного расширения:\n\n```text\n'+'\n'.join(tree)+'\n```\n').encode('utf-8'))
    unchanged=[p for p in old if p not in mapping]
    assert all(p.read_bytes()==old[p] for p in unchanged)
    assert all(dst.read_bytes()==old[src] for src,dst in mapping.items())
    allowed=set(old)|set(mapping.values())|set(changed_sources)
    assert all(p.is_file() and digest(p.read_bytes())==h for p,h in corpus.items() if p not in allowed), 'Unrelated original note changed'
    report={'original_files':len(old),'final_files':len(list(BASE.rglob('*.md'))),'original_files_unchanged_in_place':len(unchanged),'original_files_moved':len(mapping),
            'mapping':canonical,'original_sha256':{'Synced/'+p.relative_to(ROOT).as_posix():digest(data) for p,data in old.items()},
            'updated_link_sources':[p.relative_to(ROOT).as_posix() for p in changed_sources], 'previous_link_issues':previous_issues,
            'official_references':['https://docs.nats.io/concepts/jetstream','https://pulsar.apache.org/docs/next/concepts-overview/','https://www.rabbitmq.com/docs/upgrade']}
    REPORT.parent.mkdir(parents=True,exist_ok=True)
    REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ['mapping','original_sha256','previous_link_issues','official_references']},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
