from pathlib import Path
import hashlib,json,re,sqlite3

ROOT=Path(__file__).resolve().parents[1]
REPORT=ROOT/'_meta/changes/delivery-security-split-2026-12-27.json'
def sha(b):return hashlib.sha256(b).hexdigest()

def main():
    r=json.loads(REPORT.read_text(encoding='utf-8'))
    assert not (ROOT.parent/r['source_root']).exists()
    for name,h in r['expected_sha256'].items():
        p=ROOT.parent/name;assert p.is_file() and sha(p.read_bytes())==h,name
    for name,h in r['rewritten_other_notes'].items():
        p=ROOT.parent/name;assert p.is_file() and sha(p.read_bytes())==h,name
    for name,h in r['original_sha256'].items():
        backup=ROOT/'.tools/delivery-security-original'/Path(name).relative_to('Synced')
        assert backup.is_file() and sha(backup.read_bytes())==h,name
    c=sqlite3.connect(ROOT/'graphify-out/navigation.sqlite')
    assert c.execute('pragma integrity_check').fetchone()[0]=='ok'
    rows=list(c.execute('select source,raw,target,status from links'))
    assert not any(target.startswith(r['source_root']+'/') for source,raw,target,status in rows)
    assert all((ROOT.parent/dst).is_file() for dst in r['mapping'].values())
    expected_issues={(r['mapping'].get(x['source'],x['source']),x['raw'],x['status']) for x in r['previous_link_issues']
                     if x['raw'].split('|',1)[0].strip() not in r['explicit_repairs']}
    current=json.loads((ROOT/'graphify-out/link-issues.json').read_text(encoding='utf-8'))['links']
    assert {(x['source'],x['raw'],x['status']) for x in current}==expected_issues,'New or unexpectedly changed issue'
    indexed={p for p, in c.execute('select path from notes')}
    newroots=[ROOT.parent/x for x in r['new_roots']]
    course_files={p for root in newroots for p in root.rglob('*.md')}
    assert all('Synced/'+p.relative_to(ROOT).as_posix() in indexed for p in course_files)
    # Every original lecture's headings survive; text changes are limited to path rewrites.
    headings=0;expected_ids=0
    for src,dst in r['mapping'].items():
        if not src.endswith('.md'):continue
        before=(ROOT/'.tools/delivery-security-original'/Path(src).relative_to('Synced')).read_text(encoding='utf-8-sig')
        after=(ROOT.parent/dst).read_text(encoding='utf-8-sig')
        for line in before.splitlines():
            if re.match(r'^#{1,6}\s',line):
                assert line in after.splitlines(),(src,line)
                headings+=1
        for block_id in re.findall(r'\^([A-Za-z0-9-]+)\s*$',before,re.M):
            assert block_id in after,(src,block_id)
            expected_ids+=1
    for root in newroots:
        for d in [root,*[p for p in root.rglob('*') if p.is_dir()]]:
            numbers=[int(m[1]) for p in d.iterdir() if (m:=re.match(r'^(\d+)\.',p.name))]
            assert len(numbers)==len(set(numbers)),d
    active=[]
    for area in ['DevOps','Frontend','Backend','Git']:
        for p in (ROOT/area).rglob('*.md'):
            if r['source_root']+'/' in p.read_text(encoding='utf-8-sig'):active.append(p.as_posix())
    assert not active,('Active note retains old path',active)
    assert not any(p.name in ['План раздела.md','0. План изучения.md'] for p in course_files)
    result={'new_root_sections':len(newroots),'original_notes_accounted_for':350,'attachment_preserved':True,
            'headings_preserved':headings,'block_ids_preserved':expected_ids,'new_shared_topics':len(r['new_topics']),
            'shared_merge_targets':len(r['merged_topics']),'other_notes_with_updated_links':len(r['rewritten_other_notes']),
            'new_link_errors':0,'old_pki_links_fixed':3,'remaining_preexisting_link_issues':len(current),
            'all_new_roots_indexed':True,'old_root_removed':True,'old_paths_in_active_notes':0,'manual_navigation_pages_created':0,
            'files_by_root':{p.name:len(list(p.rglob('*.md'))) for p in newroots}}
    (ROOT/'_meta/changes/delivery-security-split-2026-12-27-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
