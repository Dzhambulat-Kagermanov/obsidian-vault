from pathlib import Path
import hashlib,json,re,sqlite3
from tree_sitter import Language,Parser
import tree_sitter_bash,yaml

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'DevOps/Контейнеризация и оркестрация/0. Фундаментальные концепции контейнеризации'
def main():
    parser=Parser(Language(tree_sitter_bash.language()))
    counts={'notes':0,'bash_blocks_syntax_checked':0,'yaml_documents_checked':0,'mermaid_diagrams_structurally_checked':0,'wikilinks_checked':0,'words':0}
    texts={p:p.read_text(encoding='utf-8') for p in BASE.glob('*.md')}
    for p,t in texts.items():
        counts['notes']+=1;counts['words']+=len(t.split())
        assert '\ufffd' not in t,p
        blocks=re.findall(r'^```([^\n]*)\n(.*?)^```\s*$',t,re.M|re.S)
        for lang,code in blocks:
            if lang=='bash':
                assert not parser.parse(code.encode()).root_node.has_error,(p.name,code)
                counts['bash_blocks_syntax_checked']+=1
            elif lang=='yaml':
                data=yaml.safe_load(code)
                assert data['apiVersion']=='apps/v1' and data['spec']['replicas']==2
                assert data['spec']['selector']['matchLabels']==data['spec']['template']['metadata']['labels']
                assert data['spec']['template']['spec']['containers'][0]['securityContext']['allowPrivilegeEscalation'] is False
                counts['yaml_documents_checked']+=1
            elif lang=='mermaid':
                assert code.startswith('flowchart'),p.name
                assert all('"' in match for match in re.findall(r'\[[^\]]+\]',code)),p.name
                counts['mermaid_diagrams_structurally_checked']+=1
                remainder=t[t.index(code)+len(code):].lstrip()
                assert remainder.startswith('```') and re.search(r'[А-Яа-я]',remainder.split('```',1)[1].split('##',1)[0]),p.name
        sections=['## Вопросы для самопроверки','## Итоги — что было разобрано','## Связанные заметки','## Глоссарий']
        offsets=[t.index(s) for s in sections];assert offsets==sorted(offsets),p.name
        for s in sections:assert t.count(s)==1
        assert t.startswith('# '+p.stem+'\n'),p.name
        assert re.search(r'\n---\n\n#[^\s#]',t),p.name
        for raw in re.findall(r'\[\[([^\]\n]+)\]\]',t):
            target,sep,alias=raw.partition('|');name,mark,anchor=target.partition('#')
            assert sep and alias and name.startswith('Synced/') and name.endswith('.md'),(p.name,raw)
            file=ROOT.parent/name;assert file.is_file(),raw
            if mark:
                target_text=texts.get(file,file.read_text(encoding='utf-8-sig'))
                headings=[re.sub(r'^#{1,6}\s+','',line).strip() for line in target_text.splitlines() if re.match(r'^#{1,6}\s',line)]
                assert headings.count(anchor)==1,raw
            counts['wikilinks_checked']+=1
    # Existing first-note headings retain their anchors after extension.
    original=ROOT/'.tools/container-foundations-original'/next(p.name for p in texts if p.name.startswith('1.'))
    first=next(t for p,t in texts.items() if p.name.startswith('1.'))
    for line in original.read_text(encoding='utf-8-sig').splitlines():
        if re.match(r'^#{1,6}\s',line):assert line in first.splitlines(),line
    counts['runtime_commands_executed']=False
    counts['mermaid_rendered']=False
    counts['bytes']=sum(p.stat().st_size for p in texts)
    # Run after build to audit real graph extraction as well as text syntax.
    db=sqlite3.connect(ROOT/'graphify-out/navigation.sqlite')
    indexed={p for p, in db.execute('select path from notes where instr(path,?)=1',('Synced/'+BASE.relative_to(ROOT).as_posix()+'/',))}
    assert len(indexed)==10
    bad=[x for x in db.execute("select source,line,raw,status from links where status!='ok'") if x[0] in indexed]
    assert not bad,bad
    counts['section_link_errors']=0
    record=ROOT/'_meta/changes/container-foundations-2026-12-28-verification.json'
    record.write_text(json.dumps(counts,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(counts,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
