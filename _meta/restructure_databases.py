"""One-time, checked migration of the database curriculum; all writes in Synced."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import re
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'DevOps/Базы данных и хранилища'
BACKUP = ROOT / '.tools/database-structure-original'
REPORT = ROOT / '_meta/changes/databases-2026-12-27.json'
plan = {}
mapping = {}

def add(folder, titles):
    names = [t.strip() for t in titles.strip().splitlines() if t.strip()]
    plan[folder] = [BASE / folder / f'{i}. {title}.md' for i, title in enumerate(names, 1)]
    return plan[folder]

f = add('0. Основы работы с данными', '''
Модели данных и выбор СУБД
OLTP и OLAP — нагрузки и критерии выбора
ACID, BASE и гарантии транзакций
Изоляция транзакций и аномалии конкурентного доступа
Согласованность данных и модели consistency
CAP, сетевые разделения и компромиссы
Строчное и колоночное хранение
Индексы и способы доступа к данным
Журналы изменений, WAL и crash recovery
Репликация — модели и гарантии
Вертикальное и горизонтальное масштабирование
Партиционирование и шардирование
SQL — основные конструкции и работа с данными
Схемы, ограничения и целостность данных
Кэширование — стратегии и согласованность с источником
Моделирование нагрузки и выбор архитектуры данных
''')
pg = add('1. Реляционные СУБД/1. PostgreSQL', '''
Назначение и архитектура PostgreSQL
Установка, инициализация и управление кластером
Конфигурация и применение параметров
Подключения, pg_hba.conf и TLS
Базы данных, схемы и search_path
Пользователи, роли и права доступа
Таблицы, типы данных и ограничения
MVCC, транзакции и уровни изоляции
Блокировки, deadlocks и долгие транзакции
Индексы и выбор методов доступа
EXPLAIN, статистика и оптимизация запросов
VACUUM, autovacuum, ANALYZE и bloat
Настройка памяти, WAL и дисковой нагрузки
Партиционирование таблиц
Физическая потоковая репликация
Replication Slots, lag и контроль WAL
Логическая репликация и ограничения
Switchover, failover и возвращение реплики
Подключение приложений и пулинг соединений
Расширения и управление их жизненным циклом
Мониторинг, pg_stat_statements и метрики
Логирование и диагностика неисправностей
Обновление minor и major версий
Защита данных и маршруты восстановления
Планирование ресурсов и production-архитектуры
''')
my = add('1. Реляционные СУБД/2. MySQL и MariaDB', '''
Архитектура и движки хранения
Установка и базовая конфигурация
Базы данных, таблицы и типы данных
Пользователи, привилегии и TLS
InnoDB, транзакции и уровни изоляции
Блокировки и deadlocks
Индексы, EXPLAIN и оптимизация запросов
Buffer Pool, redo, undo и настройка ресурсов
Binary Log, GTID и репликация
Отставание реплик, переключение и восстановление топологии
MySQL Group Replication и InnoDB Cluster
MariaDB Galera Cluster и отличия от MySQL
Совместимость MySQL и MariaDB и миграция между ними
Мониторинг, Slow Query Log и диагностика
Обслуживание и обновление версий
Защита данных и маршруты восстановления
''')
redis = add('2. Key-Value и кэширование/1. Redis', '''
Архитектура, сценарии и границы применения
Установка и конфигурация
Типы данных и основные команды
Ключи, TTL и политики вытеснения
RDB, AOF и восстановление после сбоя
Репликация и гарантии сохранности записей
Sentinel — обнаружение отказа и failover
Redis Cluster — hash slots и маршрутизация
Изменение состава кластера и resharding
Паттерны кэширования и cache stampede
Транзакции, Lua и атомарные операции
Pub-Sub и ограничения доставки
Streams, Consumer Groups и обработка очередей
Пользователи, ACL и TLS
Память, latency и производительность
Подключения, таймауты и поведение клиентов при отказах
Мониторинг и диагностика
Обслуживание и обновления
Защита данных и восстановление из копий
Production-конфигурация и выбор топологии
''')
mongo = add('3. Документные СУБД/1. MongoDB', '''
Архитектура и компоненты
Установка и конфигурация
Документы, коллекции и BSON
Моделирование документов — embedding и references
Schema Validation и эволюция документов
CRUD и операторы запросов
Индексы, explain и оптимизация запросов
Aggregation Pipeline
Транзакции и ограничения
Read Concern, Write Concern и Read Preference
Replica Sets, выбор primary и failover
Шардирование и выбор Shard Key
Balancer, chunks и resharding
Пользователи, роли, аутентификация и TLS
Мониторинг, profiler и диагностика
Обслуживание и обновление Replica Sets и кластеров
Миграция данных и Change Streams
Защита данных и согласованное восстановление
Планирование ресурсов и production-архитектуры
''')
influx = add('4. СУБД временных рядов/1. InfluxDB', '''
Архитектура, поколения и редакции InfluxDB
Установка и базовая настройка выбранной версии
Модель временных рядов и организация данных
Schema Design и cardinality
Сбор, пакетная запись и обработка ошибок
Line Protocol и API
Языки запросов и совместимость версий
Индексация, хранение и сжатие
Retention и жизненный цикл данных
Downsampling и агрегирование
Поздние данные, временные метки и часовые пояса
Telegraf и интеграция с источниками
Пользователи, токены и безопасность
Интеграция с Grafana
Защита данных и маршруты восстановления
Производительность и масштабирование
Мониторинг и диагностика
Обновление и миграция между поколениями
''')
timescale = add('4. СУБД временных рядов/2. TimescaleDB', '''
Назначение и архитектура расширения
Установка и совместимость с PostgreSQL
Hypertables, chunks и проектирование данных
Continuous Aggregates и политики обновления
Хранение, сжатие и retention с учётом версии
Запросы и оптимизация
Мониторинг, обслуживание и обновления
''')
click = add('5. Аналитические СУБД/1. ClickHouse', '''
Назначение, архитектура и сценарии OLAP
Установка и конфигурация
Базы данных, таблицы и типы данных
MergeTree и семейство движков
Партиционирование, Primary Key и ORDER BY
Parts, merges и контроль мелких вставок
SQL и аналитические функции
Materialized Views и обработка данных
Импорт, экспорт и интеграции
TTL и жизненный цикл данных
Mutations, удаления и изменение схем
Репликация и ReplicatedMergeTree
Distributed Tables и маршрутизация запросов
ClickHouse Keeper и координация
Кластеризация, Distributed DDL и масштабирование
Пользователи, роли, квоты и безопасность
Оптимизация запросов и управление ресурсами
Storage Policies и объектное хранение
Защита данных и восстановление кластеров
Мониторинг и диагностика
Обслуживание и обновление кластера
Production-архитектуры и планирование ёмкости
''')
storage = add('6. Системы хранения данных/0. Основы хранения', '''
Блочное, файловое и объектное хранение
Software-Defined Storage и границы ответственности
S3 — модель объектов, API и совместимость
Надёжность, доступность и durability
Replication, Erasure Coding и failure domains
Планирование ёмкости, IOPS, latency и пропускной способности
Интеграции с NFS, SMB, iSCSI и Kubernetes CSI
''')
minio = add('6. Системы хранения данных/1. MinIO', '''
Архитектура, редакции и совместимость
Установка и базовая настройка
Buckets, Objects и организация пространства
Пользователи, Groups и Policies
MinIO Client и администрирование
S3 API и интеграция с приложениями
Versioning и работа с версиями объектов
Object Lock, retention и Lifecycle
Erasure Coding, quorum и защита данных
Распределённое развёртывание и server pools
Репликация бакетов и сайтов
TLS, шифрование и управление ключами
Планирование ёмкости, сети и failure domains
Healing, замена дисков и восстановление узлов
Расширение и обслуживание развёртывания
Производительность и диагностика
Мониторинг, аудит и алерты
Обновления и совместимость клиентов
Защита данных и независимые резервные копии
Интеграция с Kubernetes и production-архитектуры
''')
ceph = add('6. Системы хранения данных/2. Ceph', '''
Архитектура RADOS и интерфейсы хранения
Требования к дискам, сети и планирование кластера
Развёртывание и управление кластером
MON, MGR, OSD и кворум
CRUSH и failure domains
Pools, PG и репликация
Erasure Coding и выбор профилей
RBD — блочное хранилище
RBD Snapshots, Clones и Mirroring
CephFS, MDS и файловое хранение
RGW и S3-совместимое хранение
CephX, пользователи и безопасность интерфейсов
Состояния PG, peering и диагностика health
Scrubbing, deep-scrub и целостность данных
Recovery, Backfill и Rebalance
Замена OSD и обслуживание узлов
Расширение и сокращение кластера
Производительность и настройка ресурсов
Мониторинг и алерты
Обновления и совместимость компонентов
Защита данных и маршруты восстановления
Интеграции с Proxmox, Kubernetes и production-архитектуры
''')
gluster = add('6. Системы хранения данных/3. GlusterFS', '''
Архитектура, сценарии и ограничения
Установка и создание кластера
Bricks, Volumes и Translators
Distributed, Replicated и Dispersed Volumes
Quorum, Arbiter и поведение при сетевом разделении
Клиенты и монтирование
Безопасность и права доступа
Self-Heal и диагностика Split-Brain
Rebalance, расширение и сокращение томов
Замена Brick, диска и узла
Производительность и диагностика
Мониторинг и алерты
Обслуживание, обновление и миграция данных
''')
migration = add('7. Схемы и миграции/0. Принципы миграций', '''
Версионирование схем и проблемы ручных изменений
Миграции в CI-CD и порядок развёртывания
Expand-Contract и совместимость приложения со схемой
Online Schema Change и блокировки больших таблиц
Откат, Forward Fix, тестирование и восстановление после ошибки
''')
liqui = add('7. Схемы и миграции/1. Liquibase', '''
Архитектура, установка и подключение к БД
Changelog, Changesets и контроль применённых изменений
Contexts, Labels и Preconditions
Rollback и проверка миграций
CI-CD, конкурентный запуск и диагностика
''')
flyway = add('7. Схемы и миграции/2. Flyway', '''
Назначение, установка и конфигурация
Versioned и Repeatable Migrations
Schema History, Validate и Baseline
Ошибки миграций, Repair и стратегии отката
Интеграция с CI-CD и управление окружениями
''')
ha = add('8. Эксплуатация и высокая доступность/0. Общие принципы', '''
Доступность, RPO, RTO и выбор топологии
Выбор лидера, quorum и отказ сети
Split-Brain, fencing и защита от двух primary
Switchover, failover и failback
Маршрутизация чтения и записи и согласованность
Подключения, таймауты, retries и Connection Storm
Capacity Planning и нагрузочное тестирование
Регламент обслуживания и проверка сценариев отказа
''')
patroni = add('8. Эксплуатация и высокая доступность/1. Patroni', '''
Архитектура и взаимодействие с PostgreSQL
DCS, etcd и требования к кворуму
Развёртывание и bootstrap кластера
Конфигурация и управление через patronictl
Switchover, failover и режим обслуживания
Возвращение узла, Reinitialize и pg_rewind
Интеграция с HAProxy и PgBouncer
Мониторинг, диагностика и обновления
''')
pgb = add('8. Эксплуатация и высокая доступность/2. PgBouncer', '''
Архитектура и режимы пулинга
Установка и конфигурация
Аутентификация и TLS
Transaction Pooling и совместимость приложений
Лимиты, таймауты и настройка производительности
Администрирование, мониторинг и обновления
''')
proxy = add('8. Эксплуатация и высокая доступность/3. ProxySQL', '''
Архитектура и уровни конфигурации
Установка и подключение MySQL и MariaDB
Hostgroups, Query Rules и маршрутизация
Пулинг, кэширование и ограничения
Проверки состояния, репликация и переключение узлов
Безопасность, мониторинг и обслуживание
''')
hap = add('8. Эксплуатация и высокая доступность/4. HAProxy для СУБД', '''
Маршрутизация к primary и репликам и проверки ролей
Интеграция с механизмами failover и диагностика
''')
monitor = add('8. Эксплуатация и высокая доступность/5. Мониторинг', '''
Ключевые метрики и интерпретация
Настройка алертов и порогов
Экспортеры, dashboards и разделение ответственности
Диагностика по симптомам и эксплуатационные Runbooks
''')
clients = add('9. Клиенты и администрирование', '''
DBeaver — подключения, драйверы и работа с данными
pgAdmin — администрирование PostgreSQL
phpMyAdmin — администрирование MySQL и MariaDB
CLI-клиенты и диагностика подключений
Безопасный доступ, TLS и управление секретами клиентов
''')
nextcloud = add('10. Файловые платформы и совместная работа/1. Nextcloud', '''
Архитектура и компоненты
Установка и базовая настройка
Хранение файлов, БД и структура данных
Пользователи, группы и права доступа
LDAP и интеграция с Active Directory
External Storage и S3
Redis, PHP и фоновые задания
WebDAV и синхронизация клиентов
Sharing и управление общими ресурсами
Квоты, версии файлов, корзина и жизненный цикл
Безопасность и аутентификация
occ, Maintenance Mode и административные операции
Обновление и совместимость приложений
Производительность и масштабирование
Мониторинг и диагностика
Согласованность БД и файлов и восстановление
Миграция и перенос хранилища
Production-архитектуры и планирование ресурсов
''')

def map_group(old, new, indexes):
    sources = list((BASE / old).glob('*.md'))
    for src in sources:
        number = int(src.name.split('.', 1)[0])
        mapping[src] = new[indexes[number] - 1]

map_group('0. Фундаментальные концепции работы с данными', f, {1:6,2:3,3:2,4:7,5:10,6:11,7:12,8:13})
map_group('1. Реляционные СУБД (OLTP)/1. PostgreSQL', pg, {1:1,2:3,3:6,4:20,5:21})
map_group('1. Реляционные СУБД (OLTP)/2. MySQL, MariaDB (Обзорно)', my, {1:1,2:9})
map_group('2. NoSQL и специализированные СУБД/1. Key-Value и кэширование/1. Redis', redis, {1:1,2:2,3:3,4:4,5:5,6:6,7:7,8:8,9:13,10:14,11:15,12:17,13:20})
map_group('2. NoSQL и специализированные СУБД/2. Time-Series Databases/1. InfluxDB', influx, {1:1,2:2,3:3,4:5,5:6,6:7,7:8,8:9,9:12,10:13,11:14,12:15,13:16,14:17})
map_group('3. Документоориентированные СУБД/1. MongoDB', mongo, {1:1,2:2,3:3,4:6,5:7,6:8,7:9,8:11,9:12,10:14,11:15,12:19})
map_group('4. Аналитические СУБД (OLAP)/1. ClickHouse', click, {1:1,2:2,3:3,4:4,5:5,6:7,7:8,8:9,9:12,10:15,11:16,12:17,13:19,14:20})
map_group('5. Объектные и распределенные хранилища/1. Концепции объектного хранилища', storage, {1:1,2:3})
map_group('5. Объектные и распределенные хранилища/2. MinIO', minio, {1:1,2:2,3:3,4:4,5:5,6:6,7:8,8:9,9:11,10:12,11:19,12:17,13:20,14:13})
map_group('5. Объектные и распределенные хранилища/3. Распределенные файловые системы и протоколы/1. Ceph', ceph, {1:1,2:3,3:4,4:5,5:6,6:8,7:10,8:11,9:12,10:15,11:18,12:19,13:22})
map_group('5. Объектные и распределенные хранилища/3. Распределенные файловые системы и протоколы/2. GlusterFS', gluster, {1:1,2:2,3:3,4:4,5:6,6:7,7:8,8:11,9:12})
map_group('6. Управление схемами и миграции', migration, {1:1,2:1,3:1,4:2,5:4})
# The two tool introductions have their own home, not the common principles page.
for src in list(mapping):
    if src.parent == BASE / '6. Управление схемами и миграции':
        if src.name.startswith('2.'): mapping[src] = liqui[1]
        if src.name.startswith('3.'): mapping[src] = flyway[1]
map_group('7. Эксплуатация, HA и проксирование/1. Проксирование и балансировка соединений', pgb, {1:1,2:1,3:1})
for src in list(mapping):
    if src.parent.name == '1. Проксирование и балансировка соединений':
        if src.name.startswith('2.'): mapping[src] = proxy[2]
        if src.name.startswith('3.'): mapping[src] = hap[0]
map_group('7. Эксплуатация, HA и проксирование/2. Мониторинг баз данных', monitor, {1:1,2:2})
map_group('8. Инструменты администрирования и клиенты', clients, {1:1,2:2,3:4})
map_group('9. Специализированные приложения/1. Nextcloud', nextcloud, {1:1,2:2,3:3,4:4,5:5,6:6,7:7,8:8,9:9,10:11,11:13,12:14,13:15,14:18})
for old, folder, title in [
 ('2. NoSQL и специализированные СУБД/2. Time-Series Databases/2. Сценарии.md','4. СУБД временных рядов','Сценарии временных рядов и выбор СУБД'),
 ('3. Документоориентированные СУБД/2. Сценарии использования, управление индексами, агрегации.md','3. Документные СУБД','Сценарии документной модели и выбор СУБД'),
 ('4. Аналитические СУБД (OLAP)/2. Сценарии.md','5. Аналитические СУБД','Сценарии аналитических нагрузок и выбор СУБД')]:
    dst = BASE / folder / ('0. ' + title + '.md')
    plan[folder] = [dst]
    mapping[BASE / old] = dst


def safe(path):
    resolved = path.resolve()
    assert resolved.is_relative_to(ROOT) and resolved != ROOT, resolved
    return resolved


def execute():
    assert not REPORT.exists(), 'Migration already executed; use its mapping instead of rerunning'
    old = {p: p.read_bytes() for p in BASE.rglob('*.md')}
    assert len(old) == 137, 'Unexpected curriculum; inspect before migrating'
    removed = [p for p in old if p not in mapping]
    assert len(removed) == 1 and removed[0].name == '3. SDN.md' and old[removed[0]] == b''
    assert len(set(mapping.values())) == len(mapping), 'Two original files map to one destination'
    targets = {p for group in plan.values() for p in group}
    assert all(p in targets for p in mapping.values())
    assert all(len(str(p.resolve())) < 255 for p in targets), 'Path too long for portable Windows use'
    for p in old:
        safe(p)
        dest = safe(BACKUP / p.relative_to(BASE))
        dest.parent.mkdir(parents=True, exist_ok=True)
        assert not dest.exists()
        dest.write_bytes(old[p])
    db = sqlite3.connect(ROOT / 'graphify-out/navigation.sqlite')
    incoming = list(db.execute('SELECT source,raw,target FROM links'))
    db.close()
    old_issues = json.loads((ROOT / 'graphify-out/link-issues.json').read_text(encoding='utf-8'))
    dest_bytes = {dst: old[src] for src, dst in mapping.items()}
    # Validate original inputs again before the first curriculum mutation.
    assert all(p.read_bytes() == data for p, data in old.items())
    for dst in sorted(targets):
        safe(dst).parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(dest_bytes.get(dst, b''))
    for src in old:
        if src not in targets:
            safe(src).unlink()
    for directory in sorted((p for p in BASE.rglob('*') if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
        safe(directory)
        if not any(directory.iterdir()): directory.rmdir()
    canonical = {'Synced/' + a.relative_to(ROOT).as_posix(): 'Synced/' + b.relative_to(ROOT).as_posix() for a,b in mapping.items()}
    updated_sources = {}
    for source, raw, target in incoming:
        if target not in canonical: continue
        current_source = canonical.get(source, source)
        src = safe(ROOT.parent / current_source)
        text = updated_sources.get(src, src.read_bytes().decode('utf-8'))
        before, sep, alias = raw.partition('|')
        _, anchor_sep, anchor = before.strip().partition('#')
        replacement = canonical[target] + ('#' + anchor if anchor_sep else '') + (sep + alias if sep else '|' + Path(canonical[target]).stem)
        updated_sources[src] = text.replace('[[' + raw + ']]', '[[' + replacement + ']]')
    for path, text in updated_sources.items(): path.write_bytes(text.encode('utf-8'))
    backup_root = ROOT / 'DevOps/Резервное копирование и восстановление'
    def wiki(path, alias=None):
        assert path.is_file(), path
        return '[[' + 'Synced/' + path.relative_to(ROOT).as_posix() + '|' + (alias or path.stem) + ']]'
    backups = {}
    for name in ['PostgreSQL','MySQL и MariaDB','MongoDB','Redis','InfluxDB','ClickHouse','MinIO','Ceph','Nextcloud']:
        matches = [p for p in backup_root.rglob('*.md') if name in p.as_posix()]
        backups[name] = matches
    # Each branch has a compact navigation page, separate from lecture content.
    for folder, files in plan.items():
        if len(files) == 1 and files[0].name.startswith('0.'): continue
        path = BASE / folder / '0. План изучения.md'
        tool = folder.split('/')[-1].split('. ',1)[-1]
        lines = ['# План изучения: ' + tool, '', 'Навигационная страница. Пустые файлы — запланированные темы; короткие исходные подсказки сохранены и не считаются готовыми лекциями.', '', '## Последовательность тем', '']
        lines += ['- ' + wiki(p) for p in files]
        links = backups.get(tool, [])
        if links:
            lines += ['', '## Резервное копирование и восстановление', '', 'Полные процедуры ведутся в отдельном разделе. Локальная тема защиты данных объясняет границы гарантий, требования к согласованности и выбор сценария; команды создания и восстановления копий здесь не дублируются.', '']
            lines += ['- ' + wiki(p) for p in sorted(links)]
        if tool == 'TimescaleDB':
            lines += ['', '## Предварительная подготовка', '', 'Общие операции PostgreSQL не дублируются; здесь разбираются особенности расширения.', '', '- ' + wiki(pg[0]), '- ' + wiki(pg[19])]
        path.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    intro = BASE / 'План раздела.md'
    lines = ['# Базы данных и хранилища — план раздела', '', 'Структура переработана 27 декабря 2026 года по поручению пользователя. Это учебный план, а не набор завершённых лекций.', '', '## Порядок изучения и границы', '', 'Начать с основ; затем выбрать нужный инструмент. Механизмы изучаются до настройки отказоустойчивости и эксплуатационных интеграций. Категории отражают основной сценарий применения и не объявляются взаимоисключающей классификацией всех возможностей продукта.', '', 'Общая теория находится в основах. Механизмы конкретной СУБД — в её разделе. Настройка Patroni и прокси — в эксплуатации. Полные backup-процедуры — в отдельной ветви резервного копирования. Nextcloud выделен как приложение поверх СУБД и хранилищ.', '', '## Ветви и инструменты', '']
    for folder in plan:
        index = BASE / folder / '0. План изучения.md'
        lines.append('- ' + wiki(index if index.exists() else plan[folder][0], folder))
    lines += ['', '## Смежные темы', '', 'Сетевые файловые и блочные протоколы уже изучаются в системном администрировании; их реализацию не нужно повторять здесь.', '']
    for fragment in ['1. Архитектура и версии NFS.md','1. Архитектура и компоненты Samba.md','1. Архитектура iSCSI и принципы работы.md']:
        matches = list((ROOT/'DevOps/Сетевое и системное администрирование').rglob(fragment))
        assert len(matches) == 1
        lines.append('- ' + wiki(matches[0]))
    lines += ['', '## Исправления исходного плана', '', 'Пустой SDN.md исключён как неоднозначная сетевая тема; он не был автоматически переименован в SDS. Software-Defined Storage запланирован самостоятельно. MySQL и MariaDB имеют общий базовый блок и отдельные темы несовместимых кластерных механизмов. Версии, редакции и доступность возможностей проверяются перед написанием каждой лекции.', '']
    intro.write_text('\n'.join(lines),encoding='utf-8')
    # A complete single-block tree makes the new hierarchy reviewable without rescanning.
    tree = ['Базы данных и хранилища/']
    def descend(folder, prefix=''):
        entries = sorted(folder.iterdir(), key=lambda p: (not p.is_dir(), [(0,int(x)) if x.isdigit() else (1,x) for x in re.split(r'(\d+)',p.name)]))
        for i,p in enumerate(entries):
            last=i==len(entries)-1
            tree.append(prefix+('└── ' if last else '├── ')+p.name+('/' if p.is_dir() else ''))
            if p.is_dir(): descend(p,prefix+('    ' if last else '│   '))
    descend(BASE)
    full = ROOT / '_meta/Структура баз данных и хранилищ.md'
    full.write_text('# Итоговая структура баз данных и хранилищ\n\nПолное дерево после переработки. Актуальные переходы: '+wiki(intro)+'\n\n```text\n'+'\n'.join(tree)+'\n```\n',encoding='utf-8')
    report = {'original_files':len(old),'original_nonempty':sum(bool(b.strip()) for b in old.values()),'planned_topics':len(targets),
              'final_files':len(list(BASE.rglob('*.md'))),'mapping':canonical,
              'original_sha256':{'Synced/'+p.relative_to(ROOT).as_posix():hashlib.sha256(data).hexdigest() for p,data in old.items()},
              'removed_empty':[p.relative_to(BASE).as_posix() for p in removed],
              'updated_link_sources':[p.relative_to(ROOT).as_posix() for p in updated_sources],
              'previous_link_issues':old_issues['links']}
    REPORT.parent.mkdir(parents=True,exist_ok=True)
    REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    assert all(dst.read_bytes() == old[src] for src,dst in mapping.items() if old[src].strip()), 'Original hint changed'
    print(json.dumps({k:v for k,v in report.items() if k not in ['mapping','original_sha256','previous_link_issues']},ensure_ascii=False,indent=2))

if __name__ == '__main__': execute()
