from pathlib import Path
import re
s=Path('DevOps/Глоссарий.md').read_text(encoding='utf-8')
for m in re.finditer(r'(?ms)^### ([^\n]+)\n(.*?)(?=^#{1,3} |\Z)',s):
 if re.search(r'контейнер|container|образ|namespace|cgroups|overlay|OCI|CRI|runtime|виртуализац|гипервизор|volume|гостевая|ядро|bind mount|слой',m[1],re.I): print('\n###',m[1],'\n',m[2][:650].strip())
