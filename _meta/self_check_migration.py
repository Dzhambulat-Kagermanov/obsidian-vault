"""Inventory and apply explicitly reviewed answers; never invent missing answers."""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "_meta/changes/self-check-answers-2027-01-01"
REPORT.mkdir(exist_ok=True)
HEADER = re.compile(r"(?m)^(#{1,6})\s+(.+)$")


def clean(s):
    return re.sub(r"[*_`]+", "", s).strip()


def parts(s):
    heads = list(HEADER.finditer(s))
    sections = []
    for i, m in enumerate(heads):
        title = clean(m[2])
        end = next((h.start() for h in heads[i+1:] if len(h[1]) <= len(m[1])), len(s))
        sections.append(dict(title=title, start=m.start(), content_start=m.end(), end=end, text=s[m.end():end]))
    return sections


def is_question(title):
    t = title.lower()
    return 'ответ' not in t and ('самопровер' in t or ('вопрос' in t and any(w in t for w in ['контроль', 'повторен', 'звезд', 'звёзд', 'глубок', 'собесед'])))


def inventory():
    out = []
    for folder in ['Backend', 'DevOps', 'Frontend', 'Git']:
        for p in sorted((ROOT / folder).rglob('*.md')):
            s = p.read_text(encoding='utf-8-sig')
            sections = parts(s)
            qs = [x for x in sections if is_question(x['title'])]
            if not qs:
                continue
            out.append(dict(id=len(out), path=p.relative_to(ROOT).as_posix(), groups=[dict(title=x['title'], text=x['text'].strip().strip('-').strip()) for x in qs], has_answers=any(x['title']=='Ответы на вопросы для самопроверки' for x in sections)))
    return out


def load():
    return json.loads((REPORT/'inventory.json').read_text(encoding='utf-8'))


def main():
    action = sys.argv[1]
    if action == 'inventory':
        rows = inventory()
        (REPORT/'inventory.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        for x in rows:
            print(x['id'], x['path'], 'groups='+str(len(x['groups'])), 'answers='+str(x['has_answers']))
        print('TOTAL', len(rows))
    elif action == 'context':
        rows=load()
        for token in sys.argv[2:]:
            x=rows[int(token)]
            s=(ROOT/x['path']).read_text(encoding='utf-8-sig')
            sections=parts(s)
            limit=min(z['start'] for z in sections if is_question(z['title']))
            body=s[:limit]
            print('\n===',x['id'],x['path'],'===')
            print('TOPICS:', '; '.join(z['title'] for z in sections if z['start']<limit)[:650])
            paras=[p.strip() for p in re.split(r'\n\s*\n',body) if len(p.strip())>65 and not p.startswith(('```','Термины:'))]
            for group in x['groups']:
                print('GROUP:',group['title'])
                items=re.split(r'(?m)^\s*(?:\d+[.)]|[-*])\s+',group['text'])
                for q in items:
                    if not q.strip() or q.strip()=='---':
                        continue
                    q=q.strip()
                    print('Q:',q)
                    words=set(re.findall(r'[a-zа-яё_][a-zа-яё_0-9-]{3,}',q.lower()))-{'почему','какие','такое','какой','когда','можно','нужно','который','раздел','разделы','вопрос','чего','если','между','через','чем','этого','этой'}
                    def score(p):
                        low=p.lower()
                        return sum(1 for w in words if w in low)+sum(2 for w in re.findall(r'`([^`]+)`',q) if w.lower() in low)
                    ranked=sorted(enumerate(paras),key=lambda a:score(a[1]),reverse=True)
                    for i,p in ranked[:1]:
                        print('SOURCE:',p[:450].replace('\n',' '))
    elif action == 'show':
        rows = load()
        for token in sys.argv[2:]:
            x=rows[int(token)]
            print('\n===',x['id'],x['path'],'===')
            s=(ROOT/x['path']).read_text(encoding='utf-8-sig')
            if '--full' in sys.argv:
                print(s)
            else:
                print(s)
    elif action == 'apply':
        rows = load()
        plans = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8-sig'))
        for key, value in plans.items():
            x=rows[int(key)]
            p=ROOT/x['path']
            s=p.read_text(encoding='utf-8-sig')
            sections=parts(s)
            qs=[z for z in sections if is_question(z['title'])]
            if not qs:
                raise ValueError('No questions: '+str(p))
            existing=[z for z in sections if z['title']=='Ответы на вопросы для самопроверки']
            block='## Ответы на вопросы для самопроверки\n\n'+value.strip()+'\n\n---\n\n'
            if existing:
                a=existing[0]
                s=s[:a['start']]+block+s[a['end']:]
            else:
                pos=max(z['end'] for z in qs)
                # Keep footer tags after the answer section for files with no following heading.
                tail=re.search(r'(?m)^(?:#[\wа-яА-Я][^\n]*|\*\*Теги:?\*\*[^\n]*|Термины:[^\n]*)$',s[max(z['content_start'] for z in qs):pos])
                if tail:
                    pos=max(z['content_start'] for z in qs)+tail.start()
                    prefix=s[:pos].rstrip()
                    if not prefix.endswith('---'):
                        prefix+='\n\n---'
                    s=prefix+'\n\n'+block+s[pos:]
                else:
                    prefix=s[:pos].rstrip()
                    if not prefix.endswith('---'):
                        prefix+='\n\n---'
                    s=prefix+'\n\n'+block+s[pos:]
            p.write_text(s,encoding='utf-8',newline='\n')
            print('UPDATED',key,x['path'])
        (REPORT/Path(sys.argv[2]).name).write_text(json.dumps(plans,ensure_ascii=False,indent=2)+'\n',encoding='utf-8') if Path(sys.argv[2]).resolve().parent!=REPORT.resolve() else None
    else:
        raise ValueError(action)


if __name__ == '__main__':
    main()
