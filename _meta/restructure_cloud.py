"""Cloud curriculum restructuring with preservation, link migration and audit."""
from pathlib import Path
import hashlib,json,re,sqlite3

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'DevOps/Облачные сервисы и модели (XaaS)'
REPORT=ROOT/'_meta/changes/cloud-2026-12-27.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def safe(p):
    p=p.resolve();assert p.is_relative_to(ROOT) and p!=ROOT,p
    return p
def main():
    assert not REPORT.exists(),'Already migrated'
    old={p:p.read_bytes() for p in BASE.rglob('*.md')}
    assert len(old)==272,'Inspect changed inputs'
    corpus={p:sha(p.read_bytes()) for area in ['DevOps','Backend','Frontend','Git'] for p in (ROOT/area).rglob('*.md')}
    mapping={}; proposed=set();corrections={}
    def add(folder,text,start=1):
        paths=[BASE/folder/f'{i}. {t.strip()}.md' for i,t in enumerate(text.strip().splitlines(),start)]
        assert not (proposed & set(paths));proposed.update(paths);return paths
    def group(folder,targets,indices):
        for src in (BASE/folder).glob('*.md'):
            mapping[src]=targets[indices[int(src.name.split('.',1)[0])]-1]
    public='5. Public cloud платформы'
    aws=add(public+'/1. Amazon Web Services (AWS)', '''Regions и Availability Zones
Ключевые сервисы и границы AWS
AWS Organizations, Accounts и Control Tower
IAM, Identity Center, Roles и Federation
VPC, Subnets, Routes, NAT и Private Endpoints
EC2, AMI, Auto Scaling и Spot Instances
S3, EBS, EFS и выбор хранения
RDS, Aurora и эксплуатация managed-баз
EKS, ECS и Fargate — выбор и эксплуатация
Lambda, EventBridge и событийные интеграции
ELB, Route 53, CloudFront и сетевой доступ
CloudWatch, CloudTrail и аудит операций
CLI, SDK, Terraform и автоматизация окружений
Multi-AZ, Backup и Disaster Recovery
Billing, Service Quotas и контроль затрат
Обновления, сбои сервисов и эксплуатационная диагностика
Well-Architected Framework
Сертификации и проверка практических навыков''')
    group(public+'/1. Amazon Web Services (AWS)',aws,{1:1,2:2,3:3,4:17,5:18})
    azure=add(public+'/2. Microsoft Azure', '''Regions, Zones и иерархия ресурсов Azure
Ключевые сервисы Azure и выбор моделей
Microsoft Entra ID, Managed Identities и Azure RBAC
VNet, Subnets, NSG, Routes и Private Link
Virtual Machines, Images и VM Scale Sets
Storage Accounts, Blob, Files и Managed Disks
Azure SQL и Managed PostgreSQL — эксплуатация
AKS, Container Apps и Container Instances
App Service, Functions и событийные интеграции
Load Balancer, Application Gateway, Front Door и DNS
Azure Monitor, Log Analytics и аудит
Key Vault, Azure Policy и защитные ограничения
Azure CLI, Bicep, Terraform и автоматизация
Зональная доступность, Backup и Disaster Recovery
Cost Management, Budgets и квоты
Обновления, Resource Health и Troubleshooting
Landing Zones и организация подписок''')
    gcp=add(public+'/3. Google Cloud (GCP)', '''Regions, Zones и глобальные ресурсы GCP
Ключевые сервисы Google Cloud
Organizations, Folders, Projects и политики
BigQuery, Vertex AI и специализированные сценарии
IAM, Service Accounts и Workload Identity
VPC, Shared VPC, Firewall и Private Connectivity
Compute Engine, Images и Managed Instance Groups
Cloud Storage, диски и выбор хранения
GKE и Cloud Run — выбор и эксплуатация
Cloud SQL и managed-базы данных
Cloud Run functions, Pub-Sub и событийные приложения
Load Balancing, Cloud DNS и Cloud CDN
Cloud Monitoring, Logging и Audit Logs
gcloud, Terraform и автоматизация проектов
Доступность, Backup и Disaster Recovery
Cloud Billing, квоты и контроль затрат
Secret Manager, Cloud KMS и защитные политики
Обслуживание и диагностика инфраструктуры''')
    # Repair misplaced GCP content rather than relabelling it as Azure/Yandex.
    wrong_azure=BASE/public/'2. Microsoft Azure'
    for src in wrong_azure.glob('*.md'):
        n=int(src.name.split('.',1)[0]);mapping[src]=azure[0] if n==1 else gcp[{2:2,3:3,4:4}[n]-1]
    wrong_yandex=BASE/public/'3. Yandex Cloud и локальные провайдеры'
    yandex=add(public+'/4. Yandex Cloud', '''Организации, облака, каталоги и регионы
Ключевые сервисы Yandex Cloud
IAM, Service Accounts и Federation
VPC, Security Groups, NAT и приватный доступ
Compute Cloud, Images, Instance Groups и масштабирование
Object Storage, диски и файловые хранилища
Managed Kubernetes и интеграции
Managed PostgreSQL и эксплуатация managed-баз
Cloud Functions, Serverless Containers и события
Application Load Balancer, Network Load Balancer и DNS
Monitoring, Logging и Audit Trails
Lockbox, KMS и управление секретами
yc CLI, Terraform и автоматизация окружений
Доступность, резервирование и восстановление
Billing, квоты и управление стоимостью
Региональные особенности и доступность сервисов
Размещение данных и проверка применимости требований
Сравнение с глобальными провайдерами''')
    for src in wrong_yandex.glob('*.md'):
        n=int(src.name.split('.',1)[0]);mapping[src]=yandex[15] if n==1 else gcp[{2:2,3:3,4:4}[n]-1]
    group(public+'/4. Yandex Cloud и локальные провайдеры',yandex,{1:16,2:2,3:17,4:18})
    add(public+'/6. Локальные провайдеры и выбор площадки', '''Каталог требований и матрица возможностей провайдера
Договор, SLA, поддержка и проверка доступности услуг
Размещение данных, связность и интеграция с инфраструктурой
Тарифы, экспорт данных и условия выхода''')
    add('0. Фундаментальные концепции облачных вычислений', '''Частное облако, виртуализация и HCI — границы понятий
Регионы, зоны, Failure Domains и размещение нагрузки
Data Residency, Sovereignty и критерии размещения данных''',10)
    add('1. IaaS (Инфраструктура как услуга)', '''Cloud-Init, Metadata Service и безопасная инициализация
Квоты, IP-адреса, Capacity и ограничения ресурсов
Spot, Preemptible, Placement и поведение при вытеснении''',9)
    paas='2. PaaS и CaaS (Платформа и Контейнеры как услуга)'
    add(paas+'/1. PaaS (Platform as a Service)', '''Конфигурация приложений, секреты и Health Checks
Deployment, Rollback и совместимость runtime
State, Persistent Storage и горизонтальное масштабирование
Обслуживание managed-платформы и границы ответственности''',7)
    add(paas+'/2. CaaS (Container as a Service)', '''Control Plane, Worker Nodes и обновление managed-кластеров
Облачные IAM, Network и Storage интеграции Kubernetes
Quotas, Autoscaling и стоимость контейнерных платформ''',5)
    serverless='3. FaaS и Serverless (Функция как услуга)'
    specialized='4. Специализированные XaaS-сервисы'
    old_baas=BASE/serverless/'5. BaaS (Backend as a Service)'
    new_baas=BASE/specialized/'7. BaaS (Backend as a Service)'
    for p in old_baas.glob('*.md'):mapping[p]=new_baas/p.name
    add(specialized+'/7. BaaS (Backend as a Service)', '''Модель BaaS, Auth, Data API и границы ответственности
Безопасность доступа, резервное копирование и восстановление
Интеграции, миграция данных и Exit Strategy''',4)
    add(specialized+'/6. SaaS и корпоративные приложения', '''SaaS — модель, Tenancy и границы администрирования
SSO, Federation, SCIM и жизненный цикл пользователей
API, интеграции и управление доступом
Экспорт, резервирование и восстановление данных SaaS
Лицензии, ограничения, SLA и завершение использования''')
    add(serverless,'''Триггеры, повторная доставка, идемпотентность и DLQ''',5)
    add(serverless,'''IAM, секреты и сетевой доступ функций
Версии, Aliases, тестирование и безопасный Deployment
Стоимость, профилирование и ограничения масштабирования''',8)
    add(specialized+'/1. DBaaS (Database as a Service)', '''Maintenance Windows, версии и параметры managed-СУБД
Приватное подключение, IAM и управление секретами
Failover, реплики и проверка гарантий SLA
Backup, PITR и обязанности клиента
Миграция данных, совместимость и выход из DBaaS''',4)
    add(specialized+'/2. STaaS (Storage as a Service)', '''Модель STaaS, классы хранения и ответственность
IAM, Private Endpoints и безопасный доступ
Lifecycle, репликация, Egress и стоимость
Восстановление объектов и границы гарантий хранения''',4)
    network=specialized+'/3. Сетевые сервисы'
    lb=add(network+'/1. LBaaS (Load Balancer as a Service)', '''Elastic Load Balancing — семейство и выбор типа
AWS Application Load Balancer
AWS Network Load Balancer
Azure Load Balancer
Cloud Load Balancing (GCP)
Gateway Load Balancer и сервисные цепочки
Yandex Cloud Load Balancers''',0)
    group(network+'/1. LBaaS (Load Balancer as a Service)',lb,{1:2,2:3,3:1,4:4,5:5})
    fw_old=BASE/network/'2. FWaaS (Firewall as a Service)'
    fw=network+'/2. Сетевые Firewall и защита веб-приложений'
    firewall=add(fw+'/1. Сетевые межсетевые экраны', '''Azure Firewall
AWS Network Firewall
Google Cloud NGFW''')
    waf=add(fw+'/2. WAF и защита HTTP', '''AWS WAF
Google Cloud Armor
Cloudflare WAF
Управление правилами, ложными срабатываниями и логированием''')
    for p in fw_old.glob('*.md'):
        mapping[p]={1:waf[0],2:firewall[0],3:waf[1],4:waf[2]}[int(p.name.split('.',1)[0])]
    add(network+'/6. Приватный доступ и сетевые границы', '''Private Endpoints и доступ к managed-сервисам
Egress, NAT и контроль исходящего трафика
Private DNS и Hybrid Name Resolution
Hub-and-Spoke, Transit и централизованная связность''')
    add(specialized+'/4. DRaaS и Backup as a Service', '''Восстановление в отдельном аккаунте и регионе
Тестирование RPO, RTO, Failover и Failback''',3)
    add(specialized+'/5. Observability as a Service/1. Managed мониторинг','''Yandex Monitoring''',4)
    add(specialized+'/5. Observability as a Service/2. Managed логирование','''Google Cloud Logging
Yandex Cloud Logging''',3)
    private='6. Private cloud платформы'
    add(private+'/1. OpenStack','''HA Control Plane и зависимости сервисов
Планирование ресурсов и границы масштабирования
Согласованное восстановление Control Plane''',5)
    add(private+'/2. Apache CloudStack','''Accounts, Domains, Projects и квоты
Зоны, сети, Virtual Routers и изоляция арендаторов
Storage, Templates и жизненный цикл VM
HA Management Server и отказоустойчивость
API, CLI и автоматизация
Мониторинг, безопасность и диагностика
Обновление и восстановление платформы
Production-архитектуры и планирование ёмкости''',4)
    vm=private+'/3. VMware vSphere и vCloud Director/4. Эксплуатация и повседневное использование'
    add(vm+'/2. Виртуальные машины','''Создание VM и VMware Tools
Templates, Content Library и Cloud-Init
Snapshots, Clones и жизненный цикл дисков
vMotion, Storage vMotion и ограничения миграции''')
    add(vm+'/3. Ресурсы и размещение','''Clusters и Resource Pools
DRS, Affinity Rules и NUMA
Capacity Planning и контроль переподписки''')
    add(vm+'/5. Хранение данных','''Datastores, VMFS и NFS
vSAN — архитектура и Storage Policies
Multipathing, отказ путей и диагностика Storage''')
    add(vm+'/7. Высокая доступность','''vSphere HA, Admission Control и Heartbeats
Maintenance Mode и эвакуация узлов
Проверка сценариев отказа и границы Fault Tolerance''')
    add(vm+'/8. Идентификация и безопасность','''SSO, Roles и Permissions
Сертификаты, секреты и аудит
Hardening и изоляция арендаторов''')
    add(private+'/5. oVirt','''VM, Templates, Storage Domains и миграция
Сеть, права доступа и безопасность
Мониторинг, обновления и восстановление Engine
Планирование миграции и совместимость платформ''',4)
    add(private+'/6. Harvester','''VM, Images, Templates и сети
Longhorn, Storage Classes и отказоустойчивость данных
Кластер, Quorum и обслуживание узлов
Интеграция с Rancher и Kubernetes
RBAC, TLS и безопасность
Backup, Restore и миграция VM
Мониторинг, обновления и Troubleshooting
Планирование ресурсов и ограничения HCI''',4)
    security='7. Облачная безопасность и соответствие'
    cspm=next((BASE/security).glob('6.*'))
    mapping[cspm]=BASE/security/'6. Cloud Security Posture Management (CSPM).md'
    add(security,'''Organization Policies, Guardrails и Policy as Code
Workload Identity, Federation и отказ от постоянных ключей
Жизненный цикл секретов, ключей и сертификатов
Аудит API, обнаружение инцидентов и реагирование
Проверка применимости требований и доказательства соответствия''',7)
    add('8. FinOps и управление затратами','''Стоимость Egress, NAT, логов и межзонального трафика
Unit Economics и стоимость единицы нагрузки
Прогнозирование, Commitment Coverage и контроль отклонений''',9)
    add('9. Миграция в облако и гибридные стратегии','''Инвентаризация, зависимости и оценка готовности
Волны миграции и проверка совместимости
Cutover, синхронизация данных и Rollback
Гибридные DNS, маршрутизация и доступ к сервисам
Проверка результатов миграции и закрытие исходной площадки''',7)
    add('10. Облачная архитектура и эксплуатация','''Landing Zones и разделение платформы и нагрузок
Accounts, Subscriptions, Projects и жизненный цикл окружений
IaC State, Drift и импорт существующих ресурсов
Каталог ресурсов, Ownership и автоматическое создание окружений
Квоты, API Rate Limits и исчерпание Capacity
Resilience — Single-Zone, Multi-Zone и Multi-Region
Наблюдаемость платформы и диагностика Control Plane
Инциденты провайдера, Health и работа с поддержкой
Обслуживание managed-сервисов и совместимость версий
Резервное копирование и проверка восстановления окружения
Управление конфигурацией, образами и секретами
Decommission, удаление ресурсов и проверка остаточных затрат''')
    # Small factual corrections only; preserve originals in the audit backup.
    def correct(path,text,reason):corrections[path]=(text.encode('utf-8'),reason)
    correct(BASE/'0. Фундаментальные концепции облачных вычислений/2. Модели развертывания.md','Public, Private, Hybrid и Community — модели развёртывания NIST. Multi-cloud — стратегия использования нескольких облаков.','Separate NIST deployment models from multi-cloud strategy')
    correct(BASE/paas/'2. CaaS (Container as a Service)/1. Концепция.md','Контейнеры как управляемый сервис: managed Kubernetes и другие платформы запуска контейнеров; границы ответственности зависят от продукта.','CaaS is not limited to managed Kubernetes')
    correct(BASE/serverless/'4. Ограничения.md','Лимиты времени выполнения, памяти, пакета, concurrency и сети проверяются отдельно для провайдера, продукта и тарифа; общего лимита 15 минут для всех FaaS нет.','Remove provider-specific limit presented as universal')
    p=BASE/specialized/'4. DRaaS и Backup as a Service/1. Disaster Recovery as a Service.md'
    correct(p,old[p].decode('utf-8').replace('пилотное освещение','Pilot Light'),'Correct mistranslation of Pilot Light')
    p=BASE/private/'6. Harvester/2. Развертывание.md'
    correct(p,old[p].decode('utf-8').replace('автоматическая настройка Ceph/Longhorn','настройка хранения Longhorn или поддерживаемого внешнего CSI с учётом версии'),'Do not claim automatic Ceph deployment')
    assert all(src in old for src in mapping)
    final={p:data for p,data in old.items() if p not in mapping}
    merges=[]
    for src,dst in mapping.items():
        if dst in final:
            assert old[src]==final[dst],('Conflicting merge',src,dst)
            merges.append(src)
        else:final[dst]=old[src]
    for dst in proposed:final.setdefault(dst,b'')
    for p,(data,reason) in corrections.items():assert p in final;final[p]=data
    path_limit=max(290,max(len(str(x.resolve())) for x in old))
    for p in final:
        safe(p);assert len(str(p.resolve()))<=path_limit,p
        assert not p.exists() or p in old,p
    # Preflight duplicate numbers before any course mutation.
    directories={p.parent for p in final}
    for p in list(directories):directories.update(a for a in p.parents if a==BASE or a.is_relative_to(BASE))
    for d in directories:
        children={p for p in directories|set(final) if p.parent==d}
        nums=[int(m[1]) for p in children if (m:=re.match(r'^(\d+)\.',p.name))]
        assert len(nums)==len(set(nums)),('Duplicate number',d)
    backup=ROOT/'.tools/cloud-structure-original'
    for p,data in old.items():
        b=safe(backup/p.relative_to(BASE));assert not b.exists()
        b.parent.mkdir(parents=True,exist_ok=True);b.write_bytes(data)
    previous=json.loads((ROOT/'graphify-out/link-issues.json').read_text(encoding='utf-8'))['links']
    db=sqlite3.connect(ROOT/'graphify-out/navigation.sqlite');incoming=list(db.execute('select source,raw,target from links'));db.close()
    assert all(p.read_bytes()==data for p,data in old.items())
    for p,data in final.items():
        p.parent.mkdir(parents=True,exist_ok=True)
        if not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
    for p in old:
        if p not in final:safe(p).unlink()
    for d in sorted((p for p in BASE.rglob('*') if p.is_dir()),key=lambda p:len(p.parts),reverse=True):
        safe(d)
        if not any(d.iterdir()):d.rmdir()
    canonical={'Synced/'+a.relative_to(ROOT).as_posix():'Synced/'+b.relative_to(ROOT).as_posix() for a,b in mapping.items() if a!=b}
    changed={}
    for source,raw,target in incoming:
        if target not in canonical:continue
        p=safe(ROOT.parent/canonical.get(source,source));t=changed.get(p,p.read_bytes().decode('utf-8'))
        before,sep,alias=raw.partition('|');_,mark,anchor=before.strip().partition('#')
        new=canonical[target]+('#'+anchor if mark else '')+(sep+alias if sep else '|'+Path(canonical[target]).stem)
        changed[p]=t.replace('[['+raw+']]', '[['+new+']]')
    for p,t in changed.items():p.write_bytes(t.encode('utf-8'))
    assert all(p.read_bytes()==data for p,data in final.items())
    allowed=set(old)|set(final)|set(changed)
    assert all(p.is_file() and sha(p.read_bytes())==h for p,h in corpus.items() if p not in allowed)
    for src,dst in mapping.items():assert final[dst]==old[src],src
    report={'original_files':len(old),'final_files':len(final),'new_topic_files':len(set(final)-set(old)-set(mapping.values())),
            'mapping':canonical,'identical_duplicates_merged':len(merges),
            'original_sha256':{'Synced/'+p.relative_to(ROOT).as_posix():sha(b) for p,b in old.items()},
            'corrections':{'Synced/'+p.relative_to(ROOT).as_posix():{'reason':reason,'sha256':sha(b)} for p,(b,reason) in corrections.items()},
            'updated_link_sources':[p.relative_to(ROOT).as_posix() for p in changed], 'previous_link_issues':previous,
            'manual_navigation_pages_created':0,
            'boundaries':{'models':'Provider-neutral guarantees, responsibilities and selection criteria; examples link to implementation topics.',
                          'providers':'Concrete IAM, networks, deployment, limits and operations; do not duplicate model theory.',
                          'private':'Virtualization and HCI are building blocks, not automatically NIST-compliant private clouds. Detailed Proxmox paths preserved.',
                          'backup':'Cloud integration and responsibility here; full generic procedures stay in the existing backup section.'},
            'official_references':['https://www.nist.gov/publications/nist-definition-cloud-computing','https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/','https://cloud.google.com/resource-manager/docs/cloud-platform-resource-hierarchy','https://yandex.cloud/en/docs/resource-manager/concepts/resources-hierarchy','https://docs.aws.amazon.com/controltower/latest/userguide/aws-multi-account-landing-zone.html','https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/what-is-load-balancing.html','https://docs.harvesterhci.io/v1.5/advanced/storagenetwork/']}
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ['mapping','original_sha256','previous_link_issues','official_references','boundaries','corrections']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
