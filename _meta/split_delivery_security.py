"""Split delivery/security curriculum; centralize shared topics, preserve notes and links."""
from pathlib import Path
from collections import defaultdict
from urllib.parse import unquote
import hashlib,json,re,sqlite3

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'DevOps/CI-CD, артефакты, тестирование и DevSecOps'
REPORT=ROOT/'_meta/changes/delivery-security-split-2026-12-27.json'
NAMES=['CI-CD','Тестирование и обеспечение качества','Управление артефактами',
       'DevSecOps и безопасность цепочки поставок','Управление идентификацией и доступом (IAM)',
       'Управление секретами','PKI и криптография в инфраструктуре','Безопасность инфраструктуры']
CI,TEST,ART,DEVSEC,IAM,SECRETS,PKI,SEC=[ROOT/'DevOps'/s for s in NAMES]
K8S=ROOT/'DevOps/Контейнеризация и оркестрация/8. Kubernetes — безопасность'
WIKI=re.compile(r'(!?)\[\[([^\]\n]+)\]\]')
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(p):return 'Synced/'+p.relative_to(ROOT).as_posix()
def safe(p):
    p=p.resolve();assert p.is_relative_to(ROOT) and p!=ROOT,p
    return p

def main():
    assert not REPORT.exists(),'Migration already applied'
    originals={p:p.read_bytes() for p in BASE.rglob('*') if p.is_file()}
    assert sum(p.suffix=='.md' for p in originals)==350
    assert len(originals)==351
    assert all(not p.exists() for p in [CI,TEST,ART,DEVSEC,IAM,SECRETS,PKI,SEC])
    all_notes={p:p.read_bytes() for area in ['DevOps','Frontend','Backend','Git'] for p in (ROOT/area).rglob('*.md')}
    db=sqlite3.connect(ROOT/'graphify-out/navigation.sqlite')
    old_links=list(db.execute('select source,raw,target,status from links'));db.close()
    issues=json.loads((ROOT/'graphify-out/link-issues.json').read_text(encoding='utf-8'))['links']
    mapping={}
    def subtree(old,new):
        source=BASE/old
        for p in originals:
            if p.is_relative_to(source):mapping[p]=new/p.relative_to(source)
    subtree('1. Инфраструктура пайплайнов',CI/'1. Инфраструктура пайплайнов')
    subtree('2. Платформы автоматизации',CI/'2. Платформы автоматизации')
    subtree('6. Стратегии доставки и развертывания',CI/'3. Стратегии доставки и развертывания')
    subtree('7. Сборка и публикация артефактов',CI/'4. Сборка и публикация артефактов')
    subtree('3. Обеспечение качества',TEST/'1. Практика тестирования')
    subtree('4. Управление артефактами',ART)
    security='5. DevSecOps и безопасность цепочки поставок'
    iam_old=BASE/security/'1. Управление идентификацией и доступом (IAM)'
    mapping[iam_old/'0. Концепции IAM.md']=IAM/'0. Основы/1. Концепции IAM.md'
    subtree(security+'/1. Управление идентификацией и доступом (IAM)/1. Keycloak',IAM/'1. Keycloak')
    subtree(security+'/1. Управление идентификацией и доступом (IAM)/2. Infisical',SECRETS/'1. Infisical')
    subtree(security+'/1. Управление идентификацией и доступом (IAM)/3. HashiCorp Vault',SECRETS/'2. HashiCorp Vault')
    subtree(security+'/9. PKI и криптография в инфраструктуре',PKI)
    for old,new in [('2. Статический анализ (SAST)','1. Статический анализ (SAST)'),
                    ('3. Динамический анализ (DAST) и пентестинг','2. Динамический анализ (DAST)'),
                    ('4. Анализ зависимостей (SCA)','3. Анализ зависимостей (SCA)'),
                    ('6. Безопасность Инфраструктуры как Кода','6. Безопасность IaC')]:subtree(security+'/'+old,DEVSEC/new)
    subtree(security+'/12. Безопасность и сканирование артефактов',DEVSEC/'4. Безопасность цепочки поставок')
    subtree(security+'/8. Сетевая безопасность и обнаружение вторжений',SEC/'1. Сетевая безопасность и обнаружение вторжений')
    subtree(security+'/10. Аудит, соответствие',SEC/'2. Аудит и соответствие')
    subtree(security+'/11. Реагирование на инциденты',SEC/'3. Реагирование на инциденты безопасности')
    core=BASE/'0. Фундаментальные концепции'
    core_map={
      1:SEC/'0. Основы/1. Базовые модели и принципы защиты.md',
      2:ART/'0. Основы/1. Что такое артефакты в DevOps.md',
      3:TEST/'0. Основы/1. Пирамида тестирования, V-Model и Shift Left.md',
      4:CI/'0. Основы/1. CI, Continuous Delivery и Continuous Deployment.md',
      5:ART/'0. Основы/4. Идемпотентность и воспроизводимость сборок.md',
      6:ART/'0. Основы/2. Immutable Artifacts.md',
      7:ART/'0. Основы/3. Версионирование артефактов.md',
      8:TEST/'0. Основы/2. TDD и BDD.md',
      9:TEST/'0. Основы/3. Тестовая среда.md',
      10:CI/'0. Основы/2. Метрики эффективности поставки.md',
      11:ART/'0. Основы/5. Прокси-репозитории.md',
      12:DEVSEC/'4. Безопасность цепочки поставок/7. SBOM — форматы, генерация и анализ.md'}
    for p in core.glob('*.md'):mapping[p]=core_map[int(p.name.split('.',1)[0])]
    container_old=BASE/security/'7. Безопасность контейнеров и оркестрации'
    # One shared scanner and one canonical SBOM/signature explanation.
    mapping[BASE/security/'4. Анализ зависимостей (SCA)/2. Trivy.md']=DEVSEC/'5. Общие сканеры/1. Trivy.md'
    mapping[container_old/'1. Безопасность образов и реестров/1. Trivy.md']=DEVSEC/'5. Общие сканеры/1. Trivy.md'
    mapping[container_old/'1. Безопасность образов и реестров/2. Анализ SBOM.md']=core_map[12]
    mapping[container_old/'1. Безопасность образов и реестров/3. Подпись образов.md']=DEVSEC/'4. Безопасность цепочки поставок/6. Подписание образов.md'
    mapping[BASE/security/'12. Безопасность и сканирование артефактов/4. Сканирование в registry.md']=DEVSEC/'4. Безопасность цепочки поставок/2. Интеграция сканеров в registry.md'
    mapping[container_old/'2. Runtime Security/1. Falco.md']=K8S/'18. Falco и обнаружение событий Runtime.md'
    mapping[container_old/'2. Runtime Security/2. Обнаружение аномалий.md']=K8S/'19. Обнаружение аномалий контейнерных нагрузок.md'
    mapping[container_old/'2. Runtime Security/3. Интеграция Falco с Prometheus, Grafana и SIEM-системами.md']=K8S/'20. Интеграция Falco с мониторингом и SIEM.md'
    for old,new in [('1. Kube-hunter.md','17. Kube-hunter.md'),('2. Kube-bench.md','16. Kube-bench.md'),
                    ('3. OPA Gatekeeper, Kyverno.md','15. OPA Gatekeeper и Kyverno.md'),
                    ('4. Network Policies.md','8. NetworkPolicy и сетевая изоляция.md'),
                    ('5. Security Contexts.md','6. SecurityContext и Linux Capabilities.md')]:mapping[container_old/'3. Безопасность Kubernetes'/old]=K8S/new
    # Empty general PKI placeholder reuses the already-written protection-of-CA-keys topic.
    mapping[BASE/security/'9. PKI и криптография в инфраструктуре/7. Хранение секретов.md']=PKI/'2. Инфраструктура открытых ключей/6. Защита ключей CA и HSM.md'
    assert set(mapping)==set(originals),set(originals)-set(mapping)
    grouped=defaultdict(list)
    for src,dst in mapping.items():grouped[dst].append(src)
    final={};merged={};external_before={}
    for dst,sources in grouped.items():
        safe(dst)
        chunks=[]
        if dst.exists():
            assert dst.is_relative_to(K8S),dst
            external_before[dst]=dst.read_bytes();chunks.append(external_before[dst])
        for src in sources:
            data=originals[src]
            if data.strip() and data not in chunks:chunks.append(data)
        nonempty=[data for data in chunks if data.strip()]
        if len(nonempty)<=1:final[dst]=nonempty[0] if nonempty else b''
        else:
            assert all(len(data)<1000 for data in nonempty),('Refusing to merge written lectures',dst)
            final[dst]=b'\n\n'.join(nonempty)
        if len(sources)>1 or dst.exists():merged[canonical(dst)]=[canonical(p) for p in sources]
    new_topics={
      IAM/'0. Основы/2. OAuth 2.0 и OpenID Connect — общие механизмы.md',
      IAM/'0. Основы/3. SAML, SSO и Federation.md',
      IAM/'0. Основы/4. RBAC, ABAC и проектирование полномочий.md',
      IAM/'0. Основы/5. MFA и жизненный цикл идентичностей.md',
      SECRETS/'0. Основы/1. Жизненный цикл секретов и границы ответственности.md',
      SECRETS/'0. Основы/2. Статические и динамические секреты.md',
      SECRETS/'0. Основы/3. Bootstrap Trust и машинные идентичности.md',
      SECRETS/'0. Основы/4. Ротация, отзыв и реагирование на утечку.md',
      DEVSEC/'0. Основы/1. DevSecOps и границы безопасности поставки.md',
      DEVSEC/'0. Основы/2. Threat Modeling приложения и интеграция в SDLC.md',
      DEVSEC/'0. Основы/3. Provenance, Attestations и проверка происхождения.md',
      CI/'5. Интеграционные процессы/1. Подключение общих Quality Gates и Security Gates.md',
      CI/'5. Интеграционные процессы/2. Получение временных секретов в пайплайне.md',
      CI/'5. Интеграционные процессы/3. Публикация и Promotion проверенных артефактов.md'}
    for p in new_topics:assert p not in final and not p.exists();final[p]=b''
    assert all(len(str(p.resolve()))<=max(295,max(len(str(x.resolve())) for x in originals)) for p in final)
    canonical_map={canonical(src):canonical(dst) for src,dst in mapping.items()}
    by_old={key.casefold():value for key,value in canonical_map.items()}
    # The old broken overview link pointed at a directory with an extra .md.
    bad_pki=canonical(BASE/security/'9. PKI и криптография в инфраструктуре/2. Инфраструктура открытых ключей.md')
    repairs={bad_pki:canonical(PKI/'2. Инфраструктура открытых ключей/1. Архитектура PKI и цепочка доверия.md')}
    lookup={**by_old,**{key.casefold():value for key,value in repairs.items()}}
    resolved={(s,raw):target for s,raw,target,status in old_links if target in canonical_map}
    asset=next(p for p in originals if p.suffix=='.svg')
    def rewrite(data,source):
        text=data.decode('utf-8')
        def replace(match):
            embed,raw=match.groups();target,sep,alias=raw.partition('|')
            name,marker,anchor=target.strip().partition('#')
            normalized=unquote(name).replace('\\','/').strip()
            new=lookup.get(normalized.casefold()) or lookup.get((normalized+'.md').casefold())
            if not new:
                old_target=resolved.get((source,raw))
                if old_target:new=canonical_map[old_target]
            if embed and normalized==asset.name:
                source_path=ROOT.parent/source
                if source_path.parent==asset.parent.parent:new=canonical_map[canonical(asset)]
            if not new:return match[0]
            suffix=('#'+anchor if marker else '')+(sep+alias if sep else ('' if embed else '|'+Path(new).stem))
            return embed+'[['+new+suffix+']]'
        text=WIKI.sub(replace,text)
        # Markdown links and explicit full-path examples, including URL-encoded targets.
        from urllib.parse import quote
        for before,after in sorted(canonical_map.items(),key=lambda x:len(x[0]),reverse=True):
            if before in text:text=text.replace(before,after)
            encoded=quote(before,safe='/')
            if encoded in text:text=text.replace(encoded,quote(after,safe='/'))
        return text.encode('utf-8')
    transformed={}
    for dst,data in final.items():
        if dst.suffix!='.md':transformed[dst]=data;continue
        sources=grouped.get(dst,[])
        source=canonical(sources[0]) if sources else canonical(dst)
        transformed[dst]=rewrite(data,source)
    outside_changes={}
    for p,data in all_notes.items():
        if p.is_relative_to(BASE) or p in final:continue
        updated=rewrite(data,canonical(p))
        if updated!=data:outside_changes[p]=updated
    # Service notes may link into the vault; immutable imported sources and historic JSON stay untouched.
    for p in [ROOT/'AGENTS.md',*[p for p in (ROOT/'_meta').glob('*.md')]]:
        data=p.read_bytes();updated=rewrite(data,canonical(p))
        if updated!=data:outside_changes[p]=updated
    # Preflight numbering and target collisions before all mutations.
    directories={p.parent for p in final}
    for d in list(directories):directories.update(p for p in d.parents if p.is_relative_to(ROOT/'DevOps'))
    for d in directories:
        children={p for p in directories|set(final) if p.parent==d}
        if d==K8S:children.update(K8S.iterdir())
        nums=[int(m[1]) for p in children if (m:=re.match(r'^(\d+)\.',p.name))]
        assert len(nums)==len(set(nums)),('Duplicate numbering',d)
    backup=ROOT/'.tools/delivery-security-original'
    originals_for_backup={**originals,**external_before,**{p:p.read_bytes() for p in outside_changes}}
    for p,data in originals_for_backup.items():
        b=safe(backup/p.relative_to(ROOT));assert not b.exists(),b
        b.parent.mkdir(parents=True,exist_ok=True);b.write_bytes(data)
    assert all(p.read_bytes()==data for p,data in originals.items())
    for p,data in {**transformed,**outside_changes}.items():
        safe(p).parent.mkdir(parents=True,exist_ok=True)
        if not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
    for p in originals:safe(p).unlink()
    for d in sorted((p for p in BASE.rglob('*') if p.is_dir()),key=lambda p:len(p.parts),reverse=True):
        safe(d);assert not any(d.iterdir());d.rmdir()
    safe(BASE).rmdir()
    assert all(p.read_bytes()==data for p,data in {**transformed,**outside_changes}.items())
    expected={**transformed,**outside_changes}
    for p,data in all_notes.items():
        if p.is_relative_to(BASE):continue
        assert p.read_bytes()==expected.get(p,data),('Unrelated content modified',p)
    for src,dst in mapping.items():
        if not originals[src].strip():continue
        assert originals[src] in final[dst],('Lost original material',src)
    assert sha(mapping[asset].read_bytes())==sha(originals[asset])
    report={'source_root':canonical(BASE),'new_roots':[canonical(p) for p in [CI,TEST,ART,DEVSEC,IAM,SECRETS,PKI,SEC]],
            'original_notes':350,'original_attachment_count':1,'mapping':canonical_map,
            'merged_topics':merged,'new_topics':[canonical(p) for p in sorted(new_topics)],
            'original_sha256':{canonical(p):sha(b) for p,b in originals.items()},
            'expected_sha256':{canonical(p):sha(b) for p,b in transformed.items()},
            'rewritten_other_notes':{canonical(p):sha(b) for p,b in outside_changes.items()},
            'previous_link_issues':issues,'explicit_repairs':repairs,'manual_navigation_pages_created':0,
            'ownership':{'CI-CD':'Pipeline orchestration, runner lifecycle and integration; do not repeat shared security, testing or repository theory.',
              'Тестирование и обеспечение качества':'General testing concepts, tools and execution strategy; CI integrations stay contextual.',
              'Управление артефактами':'Identity, versions, immutability, reproducibility and repository operations.',
              'DevSecOps и безопасность цепочки поставок':'SDLC security checks, shared scanners, SBOM, signing and provenance.',
              'Управление идентификацией и доступом (IAM)':'Auth protocols, permission models, federation and Keycloak configuration.',
              'Управление секретами':'General secret lifecycle plus Infisical and Vault; their PKI integration references shared PKI theory.',
              'PKI и криптография в инфраструктуре':'Infrastructure PKI, certificates and CA lifecycle.',
              'Безопасность инфраструктуры':'Network defense, audit and security incident response; Kubernetes mechanisms have one home in the existing Kubernetes section.'}}
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'original_notes':350,'moved_attachment':1,'new_roots':len(NAMES),'canonical_destinations':len(transformed),
                      'shared_merge_targets':len(merged),'new_topics':len(new_topics),'other_notes_with_updated_links':len(outside_changes)},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
