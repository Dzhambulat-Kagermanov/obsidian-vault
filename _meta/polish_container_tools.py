"""Apply reviewed precise links to the completed lecture bodies."""
from pathlib import Path
import re
from write_container_tools import FILES,ROOT

def main():
    # Each pair is chosen by the subject of the source paragraph, not by folder order.
    anchors={
        ('D1','R1'):'1. Место containerd в стеке',
        ('D1','D9'):'1. Три независимых уровня прав',
        ('D2','D9'):'3. Настройка пользовательского daemon',
        ('D2','D12'):'2. Подготовка окна обслуживания',
        ('D3','C7'):'2. Создание и обновление',
        ('D3','D11'):'3. Идемпотентный цикл',
        ('D4','D6'):'5. Multi-platform сборки',
        ('D5','D6'):'4. Секреты и SSH forwarding',
        ('D6','D5'):'2. Целостный пример HTTP-приложения',
        ('D7','C7'):'5. Stop, down и удаление данных',
        ('D8','C5'):'4. Restart policy и нездоровый сервис',
        ('D9','D2'):'3. Установка и первичная проверка',
        ('D9','C4'):'4. Secrets как файлы',
        ('D10','C2'):'2. Полный согласованный пример',
        ('D11','D3'):'2. Создание, запуск и остановка',
        ('D12','C9'):'3. Минимальная процедура релиза',
        ('D13','N7'):'2. Последовательность DNS → TCP → приложение',
        ('D13','D7'):'6. Диагностика и удаление',
        ('D13','D8'):'3. OOM, CPU throttling и дисковые ограничения',
        ('C1','C2'):'2. Полный согласованный пример',
        ('C1','C5'):'2. Порядок и depends_on',
        ('C2','C8'):'4. Проверка фактической конфигурации',
        ('C3','N3'):'1. Сеть как область имён',
        ('C3','D7'):'5. Резервное копирование и восстановление',
        ('C4','C2'):'3. Запуск и проверка',
        ('C5','C4'):'2. Подстановка и обязательные значения',
        ('C6','C2'):'2. Полный согласованный пример',
        ('C7','C9'):'3. Минимальная процедура релиза',
        ('C8','D9'):'2. Предпосылки rootless',
        ('C8','N7'):'4. Firewall без разрушения правил',
        ('C8','C4'):'5. Lifecycle секрета',
        ('C9','C2'):'2. Полный согласованный пример',
        ('N1','N2'):'1. Три разных режима',
        ('N1','N5'):'1. Когда bridge недостаточно',
        ('N1','N7'):'1. Защищаем конкретный путь запроса',
        ('N3','C3'):'2. Networks и DNS',
        ('N3','N4'):'1. Контейнерный порт и опубликованный порт',
        ('N7','C2'):'2. Полный согласованный пример',
        ('R1','R3'):'3. Config v2 и v3 без смешивания plugin IDs',
        ('R2','R5'):'4. Crictl и явный endpoint',
        ('R2','R8'):'1. От симптома к этапу lifecycle',
        ('R3','R6'):'4. CNI и sandbox',
        ('R3','R7'):'4. Registry trust и supply chain',
        ('R4','R3'):'2. Пакет и исходная проверка',
    }
    glossary=ROOT/'DevOps/Глоссарий.md'
    glossary_text=glossary.read_text(encoding='utf-8-sig')
    headings=set(re.findall(r'^#{1,6} (.+)$',glossary_text,re.M))
    terms={
        'UID':'UID (User Identifier)',
        'GID':'GID (Group Identifier)',
        'SSH':'SSH (Secure Shell)',
        'inode':'Inode',
        'Inode':'Inode',
    }
    edits=0;glossary_links=0
    for key,p in FILES.items():
        if key.startswith('F'):continue
        text=p.read_text(encoding='utf-8');body,tail=text.split('\n---\n\n## Вопросы для самопроверки',1)
        for (source,target),anchor in anchors.items():
            if source!=key:continue
            target_text=FILES[target].read_text(encoding='utf-8')
            assert re.search(r'^## '+re.escape(anchor)+r'$',target_text,re.M),(target,anchor)
            path='Synced/'+FILES[target].relative_to(ROOT).as_posix()
            body,n=re.subn(r'\[\['+re.escape(path)+r'\|',lambda m:'[['+path+'#'+anchor+'|',body,count=1)
            edits+=n
        # Add first prose occurrence only; preserve code, heading anchors, and existing links.
        seen=set();inside=False;lines=[]
        for line in body.splitlines():
            if line.startswith('```'):inside=not inside
            if not inside and not line.startswith(('#','```')):
                chunks=re.split(r'(\[\[.*?\]\]|`[^`]+`)',line)
                for i,chunk in enumerate(chunks):
                    if i%2:continue
                    for term,heading in terms.items():
                        if heading in seen:continue
                        assert heading in headings,heading
                        chunk,n=re.subn(r'(?<![\w/])'+re.escape(term)+r'(?![\w/])',lambda m:'[[Synced/DevOps/Глоссарий.md#'+heading+'|'+m.group()+']]',chunk,count=1)
                        if n:seen.add(heading);glossary_links+=1
                    chunks[i]=chunk
                line=''.join(chunks)
            lines.append(line)
        p.write_text('\n'.join(lines)+'\n---\n\n## Вопросы для самопроверки'+tail,encoding='utf-8')
    print('Precise topic links:',edits,'Verified glossary links:',glossary_links)
if __name__=='__main__':main()
