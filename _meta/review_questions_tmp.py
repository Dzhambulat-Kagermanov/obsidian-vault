from pathlib import Path
import re
p=Path('DevOps/Контейнеризация и оркестрация/0. Фундаментальные концепции контейнеризации')
for f in sorted(p.glob('*.md'),key=lambda p:int(p.name.split('.')[0])):
 s=f.read_text(encoding='utf-8'); q=s.split('## Вопросы для самопроверки',1)[1].split('## Ответы на вопросы для самопроверки',1)[0]; a=s.split('## Ответы на вопросы для самопроверки',1)[1].split('## Итоги',1)[0]; print('\n',f.name,'\n',q[:2600],'ОТВЕТЫ\n',a[:2800])
