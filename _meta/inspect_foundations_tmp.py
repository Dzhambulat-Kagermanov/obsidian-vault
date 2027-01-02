from pathlib import Path
import re
p=Path('DevOps/Контейнеризация и оркестрация/0. Фундаментальные концепции контейнеризации')
for f in sorted(p.glob('*.md'),key=lambda p:int(p.name.split('.')[0])):
 s=f.read_text(encoding='utf-8-sig'); print('\n###',f.name,'chars',len(s)); print('INTRO',s[:450].replace('\n',' ')); print('HEADINGS',' | '.join(re.findall(r'(?m)^## .+',s))); print('IMAGES',len(re.findall(r'!\[\[',s)))
