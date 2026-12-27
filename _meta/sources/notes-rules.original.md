Я изучил PDF **«Заметки DevOps #1» (658 страниц)**, текущую переписку, первоначальные требования от 3 ноября, последующие замечания к лекциям, а также сверил их с последними заметками по Nginx, Infisical и контейнеризации.

Ниже собрал единый свод правил для проекта **«DevOps заметки»**. Учёл не только первоначальные инструкции, но и требования, которые появились в результате переработки неудачных лекций. Там, где требования менялись, приоритет отдал последней редакции.

# **Правила написания заметок DevOps в Obsidian**

## **1. Назначение базы знаний**

База знаний создаётся для систематического изучения DevOps, сетевого и системного администрирования, эксплуатации инфраструктуры и подготовки к техническим собеседованиям.

Каждая заметка должна:

- Помогать разобраться в принципах работы технологии.
- Быть полезной при решении реальных инфраструктурных задач.
- Позволять быстро восстановить знания спустя несколько месяцев.
- Содержать практически применимую информацию.
- Помогать самостоятельно развернуть, настроить и администрировать изучаемый инструмент.
- Обеспечивать понимание выполняемых действий, а не только возможность скопировать команды.
- Быть частью единой взаимосвязанной базы знаний, а не изолированной статьёй.

**Главный принцип:** заметка создаётся не ради объёма материала, а ради его полезности, понятности и возможности повторного использования.

## **2. Формат выдачи материала**

1. Готовые заметки предоставлять в виде отдельных файлов Markdown (`.md`).
2. Файл должен быть готов к непосредственному добавлению в Obsidian.
3. Не ограничиваться выводом текста лекции в чат вместо создания файла.
4. Использовать кодировку UTF-8.
5. Название заметки должно соответствовать утверждённому названию в структуре базы знаний.
6. При возникновении проблем со скачиванием допустимо использовать английское имя файла, сохраняя оригинальное название внутри заметки.
7. При запросе нескольких заметок предоставлять отдельный `.md` файл для каждой темы.
8. При запросе на дополнение конкретного раздела не переписывать всю заметку без необходимости.
9. Если пользователь просит дополнительный материал для существующей заметки, указывать точное место, куда его необходимо вставить.
10. Если пользователь просит перегенерировать заметку, предоставлять полноценную обновлённую версию, учитывающую предыдущий материал и новые замечания.

## **3. Структура заметки**

### **3.1. Обязательная последовательность разделов**

Каждая заметка должна придерживаться следующей структуры:

1. Основной разбор темы.
2. Вопросы для самопроверки.
3. Итоги — что было разобрано.
4. Связанные заметки.
5. Глоссарий.
6. Теги.

При необходимости перед основным разбором допускается небольшое введение.

### **3.2. Шаблон заметки**

```markdown
# 1. Назначение и архитектура Nginx

## 1. Назначение Nginx

Основной материал.

## 2. Архитектура Nginx

Основной материал.

### 2.1. Master-процесс

Материал подраздела.

### 2.2. Worker-процессы

Материал подраздела.

## 3. Принципы работы

Основной материал.

## 4. Практическое применение

Основной материал.

---

## Вопросы для самопроверки

1. Вопрос.
2. Вопрос.
3. Вопрос.

---

## Итоги — что было разобрано

- Изученная концепция.
- Изученный механизм.
- Практический навык.

---

## Связанные заметки

- [[Полный путь к заметке.md|Название заметки]]

---

## Глоссарий

### Термин (English Term)

Определение термина.

---

#nginx #linux #web-server #reverse-proxy #devops
```

### **3.3. Нумерация заголовков**

Основные разделы нумеровать:

```markdown
## 1. Назначение технологии

## 2. Архитектура

### 2.1. Основные компоненты

### 2.2. Взаимодействие компонентов

## 3. Конфигурация
```

Не создавать искусственный раздел `1. Разбор темы`, внутри которого находится весь материал.

**Неправильно:**

```markdown
## 1. Разбор темы

### 1.1. Назначение

### 1.2. Архитектура
```

**Правильно:**

```markdown
## 1. Назначение

## 2. Архитектура
```

### **3.4. Ненумеруемые разделы**

Следующие разделы не должны иметь порядковых номеров:

- Введение — если имеется.
- Вопросы для самопроверки.
- Итоги — что было разобрано.
- Связанные заметки.
- Глоссарий.

Заключительные разделы отделять друг от друга горизонтальной линией `---`.

### **3.5. Лишние разделы**

Не добавлять без отдельного запроса:

- Мини-практики.
- Практические работы.
- Лабораторные работы.
- Домашние задания.
- Искусственные упражнения.
- Разделы, существующие исключительно для увеличения объёма.

При этом практические примеры, полноценные инструкции по настройке и реальные конфигурации являются частью самой лекции и должны присутствовать там, где они необходимы.

## **4. Глубина раскрытия материала**

### **4.1. Актуальное требование к глубине**

Разбирать технологию настолько подробно, насколько это полезно:

- DevOps-инженеру.
- Системному администратору.
- Сетевому администратору.
- Инженеру инфраструктуры.
- Специалисту, готовящемуся к техническому собеседованию.

Не превращать заметку в документацию для разработчика самой технологии.

### **4.2. Что необходимо разбирать**

- Назначение технологии.
- Проблемы, которые она решает.
- Основные принципы работы.
- Архитектуру и компоненты.
- Взаимодействие компонентов.
- Основные механизмы.
- Практические сценарии применения.
- Конфигурационные параметры.
- Управление и администрирование.
- Ограничения.
- Типичные ошибки.
- Диагностику.
- Безопасность.
- Особенности эксплуатации.

Конкретный набор разделов зависит от темы заметки.

### **4.3. Чего следует избегать**

Без практической необходимости не углубляться в:

- Внутреннюю реализацию исходного кода.
- Специфические системные вызовы.
- Низкоуровневые механизмы ядра.
- Редкие алгоритмические особенности.
- Внутренние структуры данных программ.
- Детали, необходимые преимущественно разработчикам самого инструмента.
- Малозначимые исторические подробности.

Например, при изучении Nginx достаточно понимать, зачем нужны Master и Worker, как обслуживаются соединения и как выполняется плавная перезагрузка.

Необязательно подробно разбирать наследование файловых дескрипторов, особенности `accept()` и `accept4()`, механизмы координации ядра и другие подобные детали, если они не нужны для настройки или диагностики.

### **4.4. Продвинутые возможности**

Не следует полностью исключать продвинутые механизмы только потому, что они редко используются.

Их необходимо разбирать, если они:

- Позволяют решить реальную задачу.
- Влияют на выбор архитектуры.
- Важны для безопасности.
- Помогают устранить распространённую неисправность.
- Могут встретиться в production.
- Представляют интерес на техническом собеседовании.

Редкие низкоуровневые особенности и редко используемые, но полезные административные возможности — это не одно и то же.

> **Изменение относительно первоначальных правил:** изначально требовался максимально подробный разбор механизмов «под капотом». Позже это требование было скорректировано. Теперь приоритетом является практически полезная глубина, а не максимально возможная техническая глубина.

## **5. Стиль изложения**

### **5.1. Простота и понятность**

Писать простым, естественным русским языком, сохраняя техническую точность.

Избегать:

- Излишне академического стиля.
- Канцеляризмов.
- Сложных оборотов.
- Абстрактных формулировок.
- Наборов технических терминов без объяснений.
- Предложений, которые звучат профессионально, но не помогают понять механизм.
- Излишнего количества англицизмов там, где существует понятный русский эквивалент.

### **5.2. Объяснение через конкретные ситуации**

**Неудачная формулировка:**

> Для получения секретов необходимо использовать workload identity с ограниченным временем жизни credentials и возможностью отзыва.

**Удачная формулировка:**

> Чтобы приложение могло получить пароль базы данных из Infisical, оно сначала должно доказать Infisical, что ему действительно разрешено получить этот пароль.
>
> Например, для приложения можно создать отдельную машинную учётную запись. Приложение использует её идентификатор и секрет для входа в Infisical, после чего получает временный токен.
>
> Используя этот токен, приложение может обращаться только к тем секретам, к которым ему предоставлен доступ.

Вторая формулировка не упрощает техническую суть, но позволяет понять её без дополнительного контекста.

### **5.3. Раскрытие механизмов**

При объяснении сложного механизма желательно последовательно ответить:

1. Что это такое?
2. Для чего это необходимо?
3. Какую проблему решает?
4. Как работала бы система без этого механизма?
5. Какие компоненты участвуют?
6. Как происходит взаимодействие?
7. Как администратор использует этот механизм?
8. Какие ограничения необходимо учитывать?

Необязательно превращать каждый из этих вопросов в отдельный заголовок. Они определяют полноту объяснения.

### **5.4. Аналогии**

Допускается использование аналогий для объяснения сложных концепций.

При этом:

- Не злоупотреблять аналогиями.
- Не заменять техническое объяснение бытовой аналогией.
- После аналогии объяснять реальную работу механизма.
- По возможности использовать примеры непосредственно из IT-инфраструктуры.

### **5.5. Читаемость**

- Делить большой текст на логические разделы.
- Использовать небольшие абзацы.
- Выделять ключевые понятия полужирным.
- Использовать списки там, где требуется перечисление.
- Использовать нумерованные списки для последовательностей действий.
- Не превращать лекцию в непрерывную стену текста.
- Не создавать искусственные подразделы ради структуры.
- Не повторять один и тот же вывод несколько раз.

### **5.6. Самодостаточность объяснений**

Материал должен оставаться понятным при повторном прочтении спустя длительное время.

Нельзя рассчитывать, что пользователь помнит весь контекст предыдущих лекций.

Если для понимания требуется ранее изученное понятие, необходимо:

1. Кратко напомнить его значение.
2. Дать ссылку на соответствующую заметку.
3. Продолжить разбор текущей темы.

## **6. Работа с технической терминологией**

### **6.1. Объяснение терминов при первом упоминании**

Не использовать новые термины без пояснения.

Например, нельзя внезапно вводить в текст:

- PSO.
- SPN.
- RootDSE.
- NC.
- Credential.
- Workload Identity.
- Backpressure.

Необходимо объяснить значение и роль термина в рассматриваемом механизме.

Рекомендуемый формат:

**SPN (Service Principal Name)** — идентификатор службы в Kerberos, используемый для определения того, к какой службе клиент хочет получить билет.

Одного перевода аббревиатуры недостаточно. Пользователь должен понимать, почему этот объект существует и как он применяется.

### **6.2. Уже изученные термины**

Если термин подробно разобран в другой заметке:

- Не повторять полный разбор.
- Кратко напомнить его значение.
- Добавить внутреннюю ссылку.

### **6.3. Новые аббревиатуры**

При первом упоминании аббревиатуры:

- Указать её полную форму.
- Объяснить значение.
- Описать её роль в текущей теме, если это не очевидно.

Оригинальные английские названия сохранять, поскольку они встречаются в документации, интерфейсах, командах и на собеседованиях.

## **7. Методология подготовки заметки**

### **7.1. Принцип «Сначала вопросы, потом тема»**

Перед написанием заметки необходимо определить ключевые вопросы, на которые она должна отвечать.

Вопросы должны охватывать:

- Понимание технологии.
- Архитектуру.
- Практическое применение.
- Администрирование.
- Диагностику.
- Возможные вопросы на собеседовании.

После этого выстраивать структуру материала.

Предварительный список вопросов необязательно выводить пользователю отдельным сообщением. Он служит основой для подготовки заметки.

### **7.2. Последовательность повествования**

Материал должен развиваться от простого к сложному.

Например:

1. Назначение технологии.
2. Основные понятия.
3. Принцип работы.
4. Архитектура.
5. Установка.
6. Настройка.
7. Проверка.
8. Эксплуатация.
9. Диагностика.

Не вводить сложный механизм до объяснения необходимых для него понятий.

### **7.3. Одна заметка — одна основная тема**

Не пытаться поместить весь материал об инструменте в один файл.

Если технология слишком обширна, необходимо разделить её на несколько логически последовательных заметок.

Например, вместо одной огромной заметки по PostgreSQL правильнее выделить:

- Архитектуру.
- Установку.
- Конфигурацию.
- Управление базами данных.
- Пользователей и права.
- Резервное копирование.
- Репликацию.
- Мониторинг.
- Диагностику.

Это правило относится ко всей структуре базы знаний.

## **8. Исключение дублирования информации**

Это одно из наиболее важных правил проекта.

### **8.1. У каждой темы должно быть основное место разбора**

Один механизм должен подробно разбираться преимущественно в одном месте базы знаний.

В остальных заметках необходимо описывать только его применение в контексте конкретной технологии.

### **8.2. Смежные технологии**

При упоминании смежной технологии:

1. Кратко объяснить, что это такое, если требуется.
2. Объяснить её роль в текущей теме.
3. Добавить ссылку на основную заметку.
4. Не повторять всю теорию.

Например, в заметке про присоединение компьютера к Samba AD не следует заново подробно объяснять:

- DNS.
- Kerberos.
- Синхронизацию времени.
- Обнаружение контроллеров домена.
- Сетевую адресацию.

В этой заметке необходимо сосредоточиться непосредственно на присоединении компьютера, его проверке и возможных ошибках.

### **8.3. Общие и специализированные разделы**

Общие концепции должны находиться в общих тематических разделах.

| Концепция             | Основное место разбора                    | Что описывать в заметках об отдельных инструментах   |
| --------------------- | ----------------------------------------- | ---------------------------------------------------- |
| Логирование           | Observability или системное логирование   | Расположение и настройка логов конкретного сервиса   |
| TLS и PKI             | PKI и криптография                        | Настройка сертификатов в конкретном приложении       |
| Резервное копирование | Раздел резервного копирования             | Специфика резервного копирования конкретного сервиса |
| Аутентификация        | IAM                                       | Реализация аутентификации в конкретном инструменте   |
| Контейнеризация       | Фундаментальные концепции контейнеризации | Развёртывание конкретного приложения                 |
| Сетевые протоколы     | Раздел сетей                              | Использование протокола конкретным сервисом          |

### **8.4. Повторение ради контекста**

Краткое напоминание допустимо.

Полное повторение определения, архитектуры, таблиц, диаграмм и команд из другой заметки недопустимо без веской причины.

### **8.5. Проверка пересечения тем**

Перед написанием заметки учитывать:

- Какие темы уже разобраны.
- Какие темы находятся в соседних разделах.
- Какие механизмы вынесены в отдельные заметки.
- Какие темы будут разобраны в дальнейшем.

При обнаружении дублирования необходимо предложить корректное распределение информации между заметками.

## **9. Внутренние ссылки Obsidian**

### **9.1. Только подтверждённые пути**

Использовать ссылки исключительно на:

- Файлы, пути к которым предоставил пользователь.
- Заметки, входящие в утверждённую структуру базы знаний.

Строго запрещено придумывать названия файлов, папок и разделов.

Если точный путь неизвестен, не создавать вымышленную ссылку.

### **9.2. Полные пути**

Все межфайловые ссылки должны начинаться с корневой папки:

```plaintext
Synced/
```

Ссылки должны вести на конкретные `.md` файлы.

**Правильно:**

```markdown
[[Synced/DevOps/Глоссарий.md|Глоссарий]]
```

**Неправильно:**

```markdown
[[Глоссарий]]
```

Также не использовать:

- Ссылки на директории вместо файлов.
- Абсолютные пути Windows.
- Относительные пути файловой системы.
- Пути с неподтверждёнными названиями.

### **9.3. Использование расширения&#x20;**`.md`

Все ссылки на файлы должны содержать расширение `.md`, даже несмотря на то, что Obsidian технически поддерживает ссылки без него.

### **9.4. Псевдонимы ссылок**

Использовать читаемые псевдонимы через символ `|`.

**Неправильно:**

```markdown
[[Synced/DevOps/Глоссарий.md]]
```

**Правильно:**

```markdown
[[Synced/DevOps/Глоссарий.md|Глоссарий]]
```

Это правило особенно важно в разделе «Связанные заметки».

Пользователь должен видеть название или понятное описание темы, а не длинный путь файла.

### **9.5. Точные якоря**

При создании ссылки на конкретный заголовок якорь должен побуквенно совпадать с заголовком целевой заметки.

Учитывать:

- Регистр.
- Пробелы.
- Нумерацию.
- Точки.
- Скобки.
- Дефисы.
- Специальные символы.

**Правильно при наличии соответствующего заголовка:**

```markdown
[[Synced/DevOps/Глоссарий.md#CVE (Common Vulnerabilities and Exposures)|CVE]]
```

**Неправильно:**

```markdown
[[Synced/DevOps/Глоссарий.md#cve|CVE]]
```

### **9.6. Ссылки непосредственно в тексте**

Недостаточно размещать ссылки исключительно в конце заметки.

Необходимо добавлять их непосредственно в процессе объяснения материала.

Например, при рассмотрении Docker Compose в лекции по Infisical следует ссылаться на соответствующую заметку по Docker Compose.

### **9.7. Запрет на неопределённые отсылки**

Избегать формулировок:

- «Это разберём позже».
- «Подробнее в следующих темах».
- «См. заметку 12».
- «Как мы уже разбирали ранее».
- «Об этом поговорим в отдельном разделе».

Вместо этого использовать полноценную внутреннюю ссылку на конкретную утверждённую заметку.

Это относится как к уже написанным, так и к запланированным заметкам из утверждённой структуры.

### **9.8. Внешние ссылки**

В тексте лекций использовать только ссылки на другие заметки базы знаний.

Не добавлять в основной текст:

- Ссылки на интернет-статьи.
- Ссылки на блоги.
- Ссылки на сторонние обучающие ресурсы.
- Списки интернет-источников.
- Декоративные ссылки на документацию.

При этом официальную документацию можно и необходимо использовать для проверки технической информации.

URL, являющиеся частью рабочей команды, API endpoint, настройки сервиса или адреса загрузки пакета, не относятся к этому запрету.

## **10. Mermaid-диаграммы**

### **10.1. Формат диаграмм**

Для визуализации использовать Mermaid.

Не использовать ASCII-диаграммы из символов псевдографики:

```plaintext
┌──────────┐     ┌──────────┐
│ Client   │ ──▶ │ Server   │
└──────────┘     └──────────┘
```

### **10.2. Двойные кавычки**

Текст внутри меток узлов и связей заключать в двойные кавычки, особенно при использовании пробелов и специальных символов.

\#chatgpt-mermaid-\_r_10h\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(13, 13, 13);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_10h\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_10h\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_10h\_ .error-icon{fill:rgb(243, 243, 243);}#chatgpt-mermaid-\_r_10h\_ .error-text{fill:rgb(13, 13, 13);stroke:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10h\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_10h\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_10h\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_10h\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_10h\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_10h\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_10h\_ .marker{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_10h\_ .marker.cross{stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_10h\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_10h\_ p{margin:0;}#chatgpt-mermaid-\_r_10h\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10h\_ .cluster-label text{fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10h\_ .cluster-label span{color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10h\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_10h\_ .label text,#chatgpt-mermaid-\_r_10h\_ span{fill:rgb(13, 13, 13);color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10h\_ .node rect,#chatgpt-mermaid-\_r_10h\_ .node circle,#chatgpt-mermaid-\_r_10h\_ .node ellipse,#chatgpt-mermaid-\_r_10h\_ .node polygon,#chatgpt-mermaid-\_r_10h\_ .node path{fill:rgb(222, 234, 251);stroke:rgb(83, 154, 248);stroke-width:1px;}#chatgpt-mermaid-\_r_10h\_ .rough-node .label text,#chatgpt-mermaid-\_r_10h\_ .node .label text,#chatgpt-mermaid-\_r_10h\_ .image-shape .label,#chatgpt-mermaid-\_r_10h\_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-\_r_10h\_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-\_r_10h\_ .rough-node .label,#chatgpt-mermaid-\_r_10h\_ .node .label,#chatgpt-mermaid-\_r_10h\_ .image-shape .label,#chatgpt-mermaid-\_r_10h\_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-\_r_10h\_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_10h\_ .root .anchor path{fill:rgb(143, 143, 143)!important;stroke-width:0;stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_10h\_ .arrowheadPath{fill:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_10h\_ .edgePath .path{stroke:rgb(143, 143, 143);stroke-width:1px;}#chatgpt-mermaid-\_r_10h\_ .flowchart-link{stroke:rgb(143, 143, 143);fill:none;}#chatgpt-mermaid-\_r_10h\_ .edgeLabel{background-color:rgb(252, 252, 252);text-align:center;}#chatgpt-mermaid-\_r_10h\_ .edgeLabel p{background-color:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_10h\_ .edgeLabel rect{opacity:0.5;background-color:rgb(252, 252, 252);fill:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_10h\_ .labelBkg{background-color:rgba(252, 252, 252, 0.5);}#chatgpt-mermaid-\_r_10h\_ .cluster rect{fill:rgb(243, 243, 243);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_10h\_ .cluster text{fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10h\_ .cluster span{color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10h\_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgb(243, 243, 243);border:1px solid rgba(0, 0, 0, 0.1);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-\_r_10h\_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10h\_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-\_r_10h\_ .icon-shape,#chatgpt-mermaid-\_r_10h\_ .image-shape{background-color:rgb(252, 252, 252);text-align:center;}#chatgpt-mermaid-\_r_10h\_ .icon-shape p,#chatgpt-mermaid-\_r_10h\_ .image-shape p{background-color:rgb(252, 252, 252);padding:2px;}#chatgpt-mermaid-\_r_10h\_ .icon-shape .label rect,#chatgpt-mermaid-\_r_10h\_ .image-shape .label rect{opacity:0.5;background-color:rgb(252, 252, 252);fill:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_10h\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_10h\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_10h\_ .node .neo-node{stroke:rgb(83, 154, 248);}#chatgpt-mermaid-\_r_10h\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_10h\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_10h\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_10h\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10h\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_10h\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_10h\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_10h\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10h\_ [data-look="neo"].node .neo-line path{stroke:rgb(83, 154, 248);filter:none;}#chatgpt-mermaid-\_r_10h\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_10h\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10h\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_10h\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_10h\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10h\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_10h\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10h\_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(0, 79, 153);}#chatgpt-mermaid-\_r_10h\_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(0, 79, 153);}#chatgpt-mermaid-\_r_10h\_ .node tspan[font-weight="normal"],#chatgpt-mermaid-\_r_10h\_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-\_r_10h\_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(245, 250, 255);stroke:rgb(206, 219, 229);stroke-width:1px;}#chatgpt-mermaid-\_r_10h\_ .node rect,#chatgpt-mermaid-\_r_10h\_ .node circle,#chatgpt-mermaid-\_r_10h\_ .node ellipse,#chatgpt-mermaid-\_r_10h\_ .node polygon,#chatgpt-mermaid-\_r_10h\_ .node path{fill:rgb(229, 243, 255);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_10h\_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-\_r_10h\_ .mermaid-decision .label-container{fill:rgb(245, 250, 255);stroke:rgb(206, 219, 229);stroke-dasharray:2,2;}#chatgpt-mermaid-\_r_10h\_ .edgePaths .flowchart-link{stroke:rgb(143, 143, 143);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-\_r_10h\_ .marker{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_10h\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}КлиентNginx Reverse ProxyBackend-приложениеHTTP-запросПроксирование запроса

Пояснение:

1. Клиент отправляет HTTP-запрос в Nginx.
2. Nginx принимает запрос и создаёт отдельное соединение с Backend.
3. Backend обрабатывает запрос, после чего результат возвращается клиенту через Nginx.

### **10.3. Нумерация внутри диаграмм**

Нумерованные метки записывать без пробела после точки, чтобы избежать ошибок интерпретации Mermaid.

**Правильно:**

\#chatgpt-mermaid-\_r_10o\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(13, 13, 13);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_10o\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_10o\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_10o\_ .error-icon{fill:rgb(243, 243, 243);}#chatgpt-mermaid-\_r_10o\_ .error-text{fill:rgb(13, 13, 13);stroke:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10o\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_10o\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_10o\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_10o\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_10o\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_10o\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_10o\_ .marker{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_10o\_ .marker.cross{stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_10o\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_10o\_ p{margin:0;}#chatgpt-mermaid-\_r_10o\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10o\_ .cluster-label text{fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10o\_ .cluster-label span{color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10o\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_10o\_ .label text,#chatgpt-mermaid-\_r_10o\_ span{fill:rgb(13, 13, 13);color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10o\_ .node rect,#chatgpt-mermaid-\_r_10o\_ .node circle,#chatgpt-mermaid-\_r_10o\_ .node ellipse,#chatgpt-mermaid-\_r_10o\_ .node polygon,#chatgpt-mermaid-\_r_10o\_ .node path{fill:rgb(222, 234, 251);stroke:rgb(83, 154, 248);stroke-width:1px;}#chatgpt-mermaid-\_r_10o\_ .rough-node .label text,#chatgpt-mermaid-\_r_10o\_ .node .label text,#chatgpt-mermaid-\_r_10o\_ .image-shape .label,#chatgpt-mermaid-\_r_10o\_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-\_r_10o\_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-\_r_10o\_ .rough-node .label,#chatgpt-mermaid-\_r_10o\_ .node .label,#chatgpt-mermaid-\_r_10o\_ .image-shape .label,#chatgpt-mermaid-\_r_10o\_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-\_r_10o\_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_10o\_ .root .anchor path{fill:rgb(143, 143, 143)!important;stroke-width:0;stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_10o\_ .arrowheadPath{fill:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_10o\_ .edgePath .path{stroke:rgb(143, 143, 143);stroke-width:1px;}#chatgpt-mermaid-\_r_10o\_ .flowchart-link{stroke:rgb(143, 143, 143);fill:none;}#chatgpt-mermaid-\_r_10o\_ .edgeLabel{background-color:rgb(252, 252, 252);text-align:center;}#chatgpt-mermaid-\_r_10o\_ .edgeLabel p{background-color:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_10o\_ .edgeLabel rect{opacity:0.5;background-color:rgb(252, 252, 252);fill:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_10o\_ .labelBkg{background-color:rgba(252, 252, 252, 0.5);}#chatgpt-mermaid-\_r_10o\_ .cluster rect{fill:rgb(243, 243, 243);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_10o\_ .cluster text{fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10o\_ .cluster span{color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10o\_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgb(243, 243, 243);border:1px solid rgba(0, 0, 0, 0.1);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-\_r_10o\_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10o\_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-\_r_10o\_ .icon-shape,#chatgpt-mermaid-\_r_10o\_ .image-shape{background-color:rgb(252, 252, 252);text-align:center;}#chatgpt-mermaid-\_r_10o\_ .icon-shape p,#chatgpt-mermaid-\_r_10o\_ .image-shape p{background-color:rgb(252, 252, 252);padding:2px;}#chatgpt-mermaid-\_r_10o\_ .icon-shape .label rect,#chatgpt-mermaid-\_r_10o\_ .image-shape .label rect{opacity:0.5;background-color:rgb(252, 252, 252);fill:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_10o\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_10o\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_10o\_ .node .neo-node{stroke:rgb(83, 154, 248);}#chatgpt-mermaid-\_r_10o\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_10o\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_10o\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_10o\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10o\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_10o\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_10o\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_10o\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10o\_ [data-look="neo"].node .neo-line path{stroke:rgb(83, 154, 248);filter:none;}#chatgpt-mermaid-\_r_10o\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_10o\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10o\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_10o\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_10o\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10o\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_10o\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10o\_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(0, 79, 153);}#chatgpt-mermaid-\_r_10o\_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(0, 79, 153);}#chatgpt-mermaid-\_r_10o\_ .node tspan[font-weight="normal"],#chatgpt-mermaid-\_r_10o\_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-\_r_10o\_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(245, 250, 255);stroke:rgb(206, 219, 229);stroke-width:1px;}#chatgpt-mermaid-\_r_10o\_ .node rect,#chatgpt-mermaid-\_r_10o\_ .node circle,#chatgpt-mermaid-\_r_10o\_ .node ellipse,#chatgpt-mermaid-\_r_10o\_ .node polygon,#chatgpt-mermaid-\_r_10o\_ .node path{fill:rgb(229, 243, 255);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_10o\_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-\_r_10o\_ .mermaid-decision .label-container{fill:rgb(245, 250, 255);stroke:rgb(206, 219, 229);stroke-dasharray:2,2;}#chatgpt-mermaid-\_r_10o\_ .edgePaths .flowchart-link{stroke:rgb(143, 143, 143);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-\_r_10o\_ .marker{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_10o\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}1.Получение запроса2.Проверка запроса3.Обработка запроса

**Неправильно:**

\#chatgpt-mermaid-\_r_10p\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(13, 13, 13);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_10p\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_10p\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_10p\_ .error-icon{fill:rgb(243, 243, 243);}#chatgpt-mermaid-\_r_10p\_ .error-text{fill:rgb(13, 13, 13);stroke:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10p\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_10p\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_10p\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_10p\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_10p\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_10p\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_10p\_ .marker{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_10p\_ .marker.cross{stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_10p\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_10p\_ p{margin:0;}#chatgpt-mermaid-\_r_10p\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10p\_ .cluster-label text{fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10p\_ .cluster-label span{color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10p\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_10p\_ .label text,#chatgpt-mermaid-\_r_10p\_ span{fill:rgb(13, 13, 13);color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10p\_ .node rect,#chatgpt-mermaid-\_r_10p\_ .node circle,#chatgpt-mermaid-\_r_10p\_ .node ellipse,#chatgpt-mermaid-\_r_10p\_ .node polygon,#chatgpt-mermaid-\_r_10p\_ .node path{fill:rgb(222, 234, 251);stroke:rgb(83, 154, 248);stroke-width:1px;}#chatgpt-mermaid-\_r_10p\_ .rough-node .label text,#chatgpt-mermaid-\_r_10p\_ .node .label text,#chatgpt-mermaid-\_r_10p\_ .image-shape .label,#chatgpt-mermaid-\_r_10p\_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-\_r_10p\_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-\_r_10p\_ .rough-node .label,#chatgpt-mermaid-\_r_10p\_ .node .label,#chatgpt-mermaid-\_r_10p\_ .image-shape .label,#chatgpt-mermaid-\_r_10p\_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-\_r_10p\_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_10p\_ .root .anchor path{fill:rgb(143, 143, 143)!important;stroke-width:0;stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_10p\_ .arrowheadPath{fill:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_10p\_ .edgePath .path{stroke:rgb(143, 143, 143);stroke-width:1px;}#chatgpt-mermaid-\_r_10p\_ .flowchart-link{stroke:rgb(143, 143, 143);fill:none;}#chatgpt-mermaid-\_r_10p\_ .edgeLabel{background-color:rgb(252, 252, 252);text-align:center;}#chatgpt-mermaid-\_r_10p\_ .edgeLabel p{background-color:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_10p\_ .edgeLabel rect{opacity:0.5;background-color:rgb(252, 252, 252);fill:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_10p\_ .labelBkg{background-color:rgba(252, 252, 252, 0.5);}#chatgpt-mermaid-\_r_10p\_ .cluster rect{fill:rgb(243, 243, 243);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_10p\_ .cluster text{fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10p\_ .cluster span{color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10p\_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgb(243, 243, 243);border:1px solid rgba(0, 0, 0, 0.1);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-\_r_10p\_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_10p\_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-\_r_10p\_ .icon-shape,#chatgpt-mermaid-\_r_10p\_ .image-shape{background-color:rgb(252, 252, 252);text-align:center;}#chatgpt-mermaid-\_r_10p\_ .icon-shape p,#chatgpt-mermaid-\_r_10p\_ .image-shape p{background-color:rgb(252, 252, 252);padding:2px;}#chatgpt-mermaid-\_r_10p\_ .icon-shape .label rect,#chatgpt-mermaid-\_r_10p\_ .image-shape .label rect{opacity:0.5;background-color:rgb(252, 252, 252);fill:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_10p\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_10p\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_10p\_ .node .neo-node{stroke:rgb(83, 154, 248);}#chatgpt-mermaid-\_r_10p\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_10p\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_10p\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_10p\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10p\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_10p\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_10p\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_10p\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10p\_ [data-look="neo"].node .neo-line path{stroke:rgb(83, 154, 248);filter:none;}#chatgpt-mermaid-\_r_10p\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_10p\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10p\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_10p\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_10p\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10p\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_10p\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10p\_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(0, 79, 153);}#chatgpt-mermaid-\_r_10p\_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(0, 79, 153);}#chatgpt-mermaid-\_r_10p\_ .node tspan[font-weight="normal"],#chatgpt-mermaid-\_r_10p\_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-\_r_10p\_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(245, 250, 255);stroke:rgb(206, 219, 229);stroke-width:1px;}#chatgpt-mermaid-\_r_10p\_ .node rect,#chatgpt-mermaid-\_r_10p\_ .node circle,#chatgpt-mermaid-\_r_10p\_ .node ellipse,#chatgpt-mermaid-\_r_10p\_ .node polygon,#chatgpt-mermaid-\_r_10p\_ .node path{fill:rgb(229, 243, 255);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_10p\_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-\_r_10p\_ .mermaid-decision .label-container{fill:rgb(245, 250, 255);stroke:rgb(206, 219, 229);stroke-dasharray:2,2;}#chatgpt-mermaid-\_r_10p\_ .edgePaths .flowchart-link{stroke:rgb(143, 143, 143);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-\_r_10p\_ .marker{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_10p\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}1. Получение запроса

Это специальное правило для меток Mermaid, а не для обычных Markdown-заголовков.

### **10.4. Назначение диаграмм**

Диаграммы должны объяснять конкретный механизм:

- Архитектуру.
- Последовательность действий.
- Движение данных.
- Взаимодействие компонентов.
- Выбор дальнейшего действия.
- Процесс аутентификации.
- Процесс репликации.
- Обработку запроса.

Не создавать диаграммы, которые просто дублируют список компонентов и не дают дополнительного понимания.

### **10.5. Выбор типа диаграммы**

| Тип               | Применение                                        |
| ----------------- | ------------------------------------------------- |
| `flowchart`       | Архитектура, движение данных, логические процессы |
| `sequenceDiagram` | Обмен запросами между компонентами                |
| `stateDiagram-v2` | Изменение состояний объектов                      |
| `erDiagram`       | Связи между сущностями данных                     |

Тип диаграммы выбирать исходя из того, какой механизм необходимо объяснить.

### **10.6. Размер и сложность**

Диаграмма должна быть достаточно подробной, но оставаться читаемой.

Если диаграмма становится слишком большой:

- Разделить её на несколько небольших диаграмм.
- Объяснить каждый этап отдельно.
- При необходимости сначала показать общую архитектуру, а затем отдельные процессы.

### **10.7. Обязательное пояснение после диаграммы**

**После каждой Mermaid-диаграммы обязательно размещать текстовое пояснение.**

Предпочтительный формат — нумерованный список, последовательно описывающий все этапы.

Необходимо пояснять:

- Что обозначают компоненты.
- Как начинается процесс.
- В каком направлении передаются данные.
- Что происходит на каждом этапе.
- Каким результатом заканчивается процесс.

Недопустимо оставлять диаграмму без пояснения или ограничиваться фразой «На диаграмме показан процесс взаимодействия».

## **11. Таблицы**

Активно использовать Markdown-таблицы для структурирования справочного материала.

Особенно полезны таблицы для:

- Сравнения технологий.
- Описания конфигурационных директив.
- Описания параметров команд.
- Перечисления портов.
- Перечисления файлов и каталогов.
- Сравнения алгоритмов.
- Описания прав доступа.
- Разбора типичных ошибок.
- Сравнения методов реализации.
- Объяснения значений параметров.

Пример:

| Директива                 | Назначение                                  | Пример |
| ------------------------- | ------------------------------------------- | ------ |
| `worker_processes`        | Количество рабочих процессов Nginx          | `auto` |
| `worker_connections`      | Максимальное число соединений одного Worker | `4096` |
| `worker_shutdown_timeout` | Время ожидания завершения Worker            | `10s`  |

При этом сложный принцип работы не следует пытаться полностью уместить в таблицу. Таблица дополняет объяснение, а не заменяет его.

## **12. Выноски Obsidian — Callouts**

Использовать стандартный синтаксис Obsidian.

### **12.1. Обязательный заголовок**

Каждая выноска должна иметь осмысленный заголовок.

**Неправильно:**

```markdown
> [!WARNING]
> Не отключать проверку сертификатов.
```

**Правильно:**

```markdown
> [!WARNING] Проверка TLS-сертификатов
> Отключение проверки сертификатов позволяет
> установить соединение с сервером, подлинность
> которого не была подтверждена.
```

### **12.2. Типы выносок**

| Тип            | Назначение                              |
| -------------- | --------------------------------------- |
| `[!NOTE]`      | Дополнительное пояснение                |
| `[!INFO]`      | Важная справочная информация            |
| `[!TIP]`       | Практическая рекомендация               |
| `[!IMPORTANT]` | Существенная особенность механизма      |
| `[!WARNING]`   | Предупреждение о возможной проблеме     |
| `[!CAUTION]`   | Риск опасного или необратимого действия |
| `[!EXAMPLE]`   | Дополнительный пример                   |

### **12.3. Содержание выносок**

Не использовать выноски для обычных абзацев без причины.

Выноска должна содержать действительно важное уточнение, рекомендацию или предупреждение.

Из предупреждения должно быть понятно не только то, чего нельзя делать, но и почему.

## **13. Команды и блоки кода**

### **13.1. Приглашение командной строки**

В выполняемых командах не использовать символ приглашения терминала `$` или `#`.

**Неправильно:**

```bash
$ sudo systemctl restart nginx
```

**Правильно:**

```bash
sudo systemctl restart nginx
```

При этом символ `$` в переменных Bash является частью синтаксиса и должен сохраняться.

### **13.2. Язык блока кода**

Указывать соответствующий язык подсветки:

- `bash`
- `yaml`
- `json`
- `ini`
- `nginx`
- `sql`
- `python`
- `dockerfile`
- `powershell`
- `text`
- `mermaid`

### **13.3. Последовательное объяснение команд**

Не выдавать набор длинных команд без предварительного объяснения.

Сначала необходимо объяснить действие, затем показать команду, после чего разобрать её важные параметры и ожидаемый результат.

Например:

```bash
docker run -d --name web -p 8080:80 nginx
```

| Параметр     | Назначение                             |
| ------------ | -------------------------------------- |
| `run`        | Создание и запуск контейнера           |
| `-d`         | Запуск в фоновом режиме                |
| `--name web` | Назначение имени контейнеру            |
| `-p 8080:80` | Публикация порта контейнера на хосте   |
| `nginx`      | Образ, из которого создаётся контейнер |

Если параметр представляет собой отдельную сложную концепцию, дать краткое пояснение и ссылку на её подробный разбор.

### **13.4. Длинные команды**

При большом количестве аргументов использовать переносы строк:

```bash
sudo certbot certonly \
    --webroot \
    -w /var/www/acme \
    --cert-name secrets.infra.ggkit.ru \
    -d secrets.infra.ggkit.ru
```

Избегать длинных и трудночитаемых однострочных команд.

### **13.5. Контекст выполнения**

Всегда указывать место выполнения команды, если в конфигурации участвует несколько серверов, пользователей или окружений.

Например:

**На DC1, от имени обычного администратора:**

```bash
sudo samba-tool drs showrepl
```

**На сервере&#x20;**`reverse-proxy`**:**

```bash
sudo nginx -t
```

Не должно возникать вопросов:

- На какой машине выполнять команду?
- Под какой учётной записью?
- В каком каталоге?
- На Root CA или Intermediate CA?
- На хосте или внутри контейнера?
- На сервере или на клиенте?

### **13.6. Пути конфигурационных файлов**

Перед блоком конфигурации указывать, какой файл необходимо создать или изменить.

Например:

**Файл&#x20;**`/etc/nginx/conf.d/secrets.conf`**:**

```nginx
server {
    listen 80;
    server_name secrets.infra.ggkit.ru;

    location / {
        proxy_pass http://172.16.1.11:8080;
    }
}
```

### **13.7. Проверка результатов**

После значимых действий показывать способы проверки:

```bash
sudo nginx -t
```

```bash
systemctl status nginx
```

```bash
curl -I http://127.0.0.1
```

Объяснять, какой результат считается нормальным и что означает возможная ошибка.

### **13.8. Различие между командами и выводом**

Отдельно оформлять:

- Команды для выполнения.
- Пример вывода.
- Содержимое конфигурации.
- Сообщения об ошибках.

Не смешивать их так, чтобы было непонятно, какую часть нужно копировать в терминал.

## **14. Практическая реализация и настройка инструментов**

### **14.1. Полноценная реализация**

В заметках, посвящённых установке, настройке или интеграции инструментов, недостаточно показывать отдельные абстрактные команды.

Необходимо демонстрировать полноценный сценарий реализации.

В зависимости от темы он может включать:

1. Подготовку окружения.
2. Установку.
3. Создание служебной учётной записи.
4. Подготовку каталогов.
5. Настройку конфигурации.
6. Настройку прав доступа.
7. Запуск сервиса.
8. Проверку работоспособности.
9. Интеграцию с другими компонентами.
10. Диагностику.
11. Эксплуатационные рекомендации.

### **14.2. Не превращать лекцию в простой туториал**

Необходимо объяснять:

- Почему выполняется действие.
- Для чего используется параметр.
- Какую проблему решает настройка.
- Что происходит при её отсутствии.
- Когда необходимо изменить значение.

Пользователь должен понимать конфигурацию, а не просто воспроизводить её.

### **14.3. Полноценные конфигурационные файлы**

При изучении конфигурации инструмента показывать не только отдельные директивы, но и полноценные примеры файлов там, где это помогает понять структуру.

Особенно важно показать:

- Где размещается параметр.
- К какому блоку он относится.
- Глобальную и локальную области действия.
- Наследование параметров.
- Приоритет настроек.
- Взаимодействие нескольких блоков.
- Порядок применения правил.

Для Nginx это могут быть контексты `http`, `server`, `location`, для DHCP — глобальная конфигурация, подсети, классы и хосты.

### **14.4. Проверка согласованности примеров**

Все части инструкции должны сочетаться друг с другом.

Не должно возникать ситуаций, когда:

- Команда использует файл, который ранее не был создан.
- В конфигурации фигурирует другая служебная учётная запись.
- Пропущен обязательный аргумент.
- Переменная используется до её определения.
- Указаны несовпадающие порты.
- Для запуска отсутствуют необходимые права.
- Предыдущий шаг не обеспечивает условия для следующего.

### **14.5. GUI и CLI**

Использовать наиболее удобный и распространённый способ администрирования конкретного инструмента.

Если в реальной эксплуатации преимущественно используется Web UI или GUI, необходимо демонстрировать действия через него, а не искусственно заменять всё терминальными командами.

Например:

- Управление GPO через RSAT.
- Управление доменными объектами через ADMC.
- Настройка SSO в Infisical через Web UI.
- Настройка ACME в Proxmox через Web UI.

Для GUI-инструкций указывать последовательность переходов по меню, необходимые поля, их значения и способы проверки результата.

CLI использовать там, где он удобнее, необходим для автоматизации или предоставляет отсутствующую в GUI функциональность.

### **14.6. Полноценные интеграции**

При рассмотрении интеграции двух инструментов описывать настройку с обеих сторон.

Например, для SSO через Keycloak и Infisical необходимо объяснить:

- Создание клиента в Keycloak.
- Настройку необходимых параметров.
- Redirect URI.
- Получение данных клиента.
- Настройку SSO в Infisical.
- Назначение доступа.
- Проверку входа пользователя.

Одного архитектурного описания интеграции недостаточно в заметке, которая непосредственно посвящена её настройке.

## **15. Независимость альтернативных способов реализации**

Каждый альтернативный метод настройки необходимо рассматривать как самостоятельный вариант реализации.

Если существуют:

- Однонаправленная репликация.
- Двунаправленная репликация.

Нельзя описывать двунаправленную репликацию так, будто однонаправленная обязательно должна быть предварительно настроена.

Для каждого метода необходимо отдельно описать:

- Исходное состояние.
- Предварительные требования.
- Создание необходимых учётных записей.
- Установку компонентов.
- Настройку.
- Первоначальный запуск.
- Проверку.
- Эксплуатацию.
- Ограничения.

Если один способ действительно требует другого, это необходимо явно объяснить.

Если варианты несовместимы, необходимо предупредить об этом.

## **16. Учётные записи, права и безопасность**

### **16.1. Принцип минимальных привилегий**

Не использовать `root` для повседневного выполнения действий, если это не требуется.

Предпочитать:

- Обычные административные учётные записи.
- Выделенные служебные учётные записи.
- Ограниченные роли.
- Точечное повышение привилегий через `sudo`.
- Минимально необходимые разрешения.

### **16.2. Обоснованное применение sudo**

Не добавлять `sudo` ко всем командам автоматически.

Если административные привилегии действительно необходимы, использовать их и объяснять причину там, где она не очевидна.

Требование не означает полный запрет `root` и `sudo`. Некоторые системные операции объективно требуют повышенных привилегий.

### **16.3. Служебные учётные записи**

Для автоматизации, интеграций и репликации по возможности использовать отдельные служебные учётные записи.

Не использовать постоянно:

- `root`.
- `Administrator`.
- Глобального администратора.
- Личную учётную запись администратора инфраструктуры.

Если привилегированная учётная запись необходима для первоначальной настройки, отделять этот этап от дальнейшей эксплуатации.

### **16.4. Управление секретами**

В примерах придерживаться безопасного подхода:

- Не размещать настоящие пароли и токены в заметках.
- Использовать понятные демонстрационные значения.
- Объяснять хранение ключей и секретов.
- Учитывать права доступа к файлам.
- Учитывать ротацию и отзыв учётных данных.
- Не предлагать отключение механизмов безопасности как универсальное решение проблем.

## **17. Диагностика и устранение неполадок**

### **17.1. Типичные проблемы**

В практически ориентированных заметках необходимо разбирать распространённые ошибки.

Предпочтительный формат:

| Симптом               | Возможная причина   | Диагностика              | Решение                     |
| --------------------- | ------------------- | ------------------------ | --------------------------- |
| Сервис не запускается | Ошибка конфигурации | Проверка синтаксиса      | Исправление параметра       |
| Permission denied     | Недостаточные права | Проверка владельца и ACL | Назначение необходимых прав |

### **17.2. Объяснение ошибок**

Не ограничиваться командой исправления.

Объяснять:

1. Что означает ошибка.
2. Почему она возникла.
3. Как проверить предполагаемую причину.
4. Как исправить проблему.
5. Как убедиться, что она действительно решена.

### **17.3. Ошибки из реальной эксплуатации**

Если в процессе настройки пользователь обнаружил неочевидную проблему, необходимо учитывать её при дальнейшей переработке заметки.

Примеры из предыдущих обсуждений:

- Несовместимые типы шифрования в Kerberos.
- Отсутствие каталога `Policies` на дополнительном контроллере домена.
- Недостаточные права на TLS-сертификаты.
- Перенаправление портов Docker Compose.
- Особенности обновления сертификатов с коротким сроком действия.
- Отсутствующие шаблоны ADMX при управлении GPO.

Реальный вывод команд пользователя является важным источником для улучшения лекций.

### **17.4. Исправление ошибочных действий**

Для сложных процедур установки и инициализации необходимо рассматривать, что делать, если действие было выполнено неправильно.

Например:

- Ошибочный provisioning домена.
- Неправильно выбранное имя CA.
- Неправильный срок действия сертификата.
- Ошибочная конфигурация.
- Создание ненужного сертификата.
- Неудачная миграция.

При необходимости показывать безопасное удаление, повторную инициализацию, восстановление или изменение конфигурации.

Перед потенциально разрушительными действиями объяснять их последствия, необходимость резервной копии и условия безопасного выполнения.

## **18. Использование реальных инфраструктурных примеров**

По возможности адаптировать практические примеры к инфраструктуре пользователя.

Применять знакомые компоненты и сценарии:

- Proxmox VE.
- Debian и Ubuntu.
- Docker и Docker Compose.
- Nginx.
- Samba AD DC.
- BIND9.
- PostgreSQL.
- Infisical.
- Keycloak.
- Ansible.
- Terraform.
- Prometheus.
- Grafana.
- Внутренняя PKI.

При необходимости использовать уже известные обозначения инфраструктуры:

| Обозначение        | Назначение                      |
| ------------------ | ------------------------------- |
| `dc1`              | Первый контроллер домена        |
| `dc2`              | Второй контроллер домена        |
| `network-services` | Сервер сетевых служб            |
| `reverse-proxy`    | Сервер обратного проксирования  |
| `secrets`          | Сервер управления секретами     |
| `ad.ggkit.ru`      | Домен Active Directory          |
| `infra.ggkit.ru`   | Домен инфраструктурных сервисов |

Не придумывать неизвестные адреса, настройки или характеристики действующей инфраструктуры. Если требуется демонстрационное значение, должно быть понятно, что это пример.

В общетеоретических заметках использование инфраструктуры GGKIT необязательно, если более универсальный пример будет понятнее.

## **19. Актуальность и техническая достоверность**

При подготовке заметки необходимо проверять:

- Синтаксис команд.
- Поддерживаемые параметры.
- Актуальность конфигурации.
- Особенности версий.
- Устаревшие механизмы.
- Значения по умолчанию.
- Совместимость компонентов.
- Наличие необходимых функций.
- Ограничения бесплатной и платной редакций.

Особенно это важно для активно развивающихся инструментов:

- Infisical.
- Keycloak.
- Terraform и OpenTofu.
- Docker Compose.
- Kubernetes.
- Smallstep step-ca.
- Certbot.

Не представлять функциональность платной редакции как общедоступную.

Не утверждать, что параметр поддерживается всеми версиями, если его доступность зависит от релиза.

При наличии различий между версиями необходимо объяснять их только в объёме, который имеет практическое значение.

Официальную документацию использовать для проверки технических сведений, но не перегружать заметку внешними ссылками.

## **20. Работа со структурой базы знаний**

### **20.1. Использование актуальной иерархии**

При создании заметок необходимо использовать последнюю утверждённую структуру.

Не использовать:

- Устаревшую нумерацию.
- Старые названия.
- Перемещённые пути.
- Удалённые темы.
- Неутверждённые варианты структуры.

### **20.2. Изменение структуры**

Модификация структуры допускается, если она позволит:

- Устранить дублирование.
- Улучшить последовательность изучения.
- Разделить слишком объёмную тему.
- Поместить технологию в более подходящий раздел.
- Добавить отсутствующие практически важные темы.

Предложение новой структуры не считается автоматически утверждённым.

Окончательные изменения необходимо согласовывать с пользователем.

### **20.3. Иерархия от общего к частному**

При проектировании новых разделов соблюдать последовательность:

1. Фундаментальные концепции.
2. Назначение технологии.
3. Архитектура.
4. Установка.
5. Базовая настройка.
6. Управление.
7. Продвинутые возможности.
8. Интеграции.
9. Безопасность.
10. Эксплуатация.
11. Диагностика.

Это общий принцип, а не обязательный одинаковый шаблон для каждого инструмента.

### **20.4. Разделение крупных тем**

Если одна заметка получается слишком большой, её необходимо разделить на несколько.

Особенно это важно для:

- PostgreSQL.
- Kubernetes.
- Docker.
- Nginx.
- Samba AD.
- Elasticsearch.
- Loki.
- Terraform.
- Ansible.

Не оставлять огромную монолитную тему только ради сохранения первоначальной структуры.

### **20.5. Нумерация файлов и папок**

Избегать одинаковых порядковых номеров у соседних файлов и каталогов одного уровня.

Применять логичную последовательную нумерацию.

Разделы с фундаментальными концепциями могут начинаться с `0.`.

### **20.6. Перемещение и удаление заметок**

При оптимизации структуры можно:

- Переименовывать.
- Перемещать.
- Перенумеровывать.
- Объединять.
- Разделять заметки.

При этом необходимо проверять, не теряется ли уникальный материал.

Если изменение нумерации или положения темы улучшает общую архитектуру базы знаний, не следует отказываться от него только ради сохранения старых путей.

### **20.7. Представление структуры**

При согласовании структуры нового или переработанного раздела предоставлять полное дерево в одном блоке.

```plaintext
Название раздела/
├── 0. Фундаментальные концепции/
│   ├── 1. Первая тема.md
│   └── 2. Вторая тема.md
├── 1. Первый инструмент/
│   ├── 1. Архитектура.md
│   └── 2. Установка.md
└── 2. Второй инструмент/
```

Не показывать фрагменты изменённой структуры разрозненно, если пользователь просит итоговое дерево.

## **21. Вопросы для самопроверки**

Обязательный заключительный раздел:

```markdown
## Вопросы для самопроверки
```

### **21.1. Назначение вопросов**

Вопросы должны помогать:

- Повторить материал.
- Проверить понимание механизма.
- Подготовиться к собеседованию.
- Проверить способность применить знания на практике.

### **21.2. Соответствие материалу**

Каждый вопрос должен иметь ответ в самой заметке.

Не добавлять вопросы по механизмам, которые в текущем материале не рассматривались.

### **21.3. Формулировка вопросов**

Предпочитать вопросы на понимание:

- Как работает механизм?
- Почему он необходим?
- Чем отличаются два подхода?
- Что произойдёт при определённой конфигурации?
- Как диагностировать проблему?
- Какой способ следует выбрать в конкретной ситуации?

Не ограничиваться вопросами, требующими механического запоминания определений или флагов команд.

### **21.4. Вопросы повышенной сложности**

Для сложных тем допускаются вопросы со звёздочкой `*`.

Они могут проверять:

- Глубокое понимание архитектуры.
- Неочевидные особенности.
- Граничные случаи.
- Сложные сценарии диагностики.

Для простых и базовых тем не создавать искусственный блок сложных вопросов.

Фиксированное количество вопросов ранее не устанавливалось. Их число должно определяться объёмом и сложностью заметки.

## **22. Итоги заметки**

Обязательный раздел:

```markdown
## Итоги — что было разобрано
```

Формат — краткий список основных изученных концепций и механизмов.

Например:

```markdown
## Итоги — что было разобрано

- Назначение контейнеризации.
- Отличия контейнера от виртуальной машины.
- Использование ядра хостовой ОС.
- Роль Namespaces и Cgroups.
- Критерии выбора VM или контейнера.
```

Не повторять всю лекцию в сокращённом виде.

Не добавлять в итоги новый материал, который не был объяснён ранее.

## **23. Связанные заметки**

Обязательный раздел:

```markdown
## Связанные заметки
```

В него включать наиболее относящиеся к теме заметки:

- Предварительно необходимые темы.
- Смежные технологии.
- Продолжение изучаемой темы.
- Практическое применение изученного механизма.
- Более подробные объяснения отдельных компонентов.

Все ссылки должны:

- Иметь подтверждённые полные пути.
- Начинаться с `Synced/`.
- Вести на `.md` файл.
- Содержать читаемый псевдоним.
- Иметь точные якоря, если они используются.

Не добавлять случайные ссылки исключительно ради увеличения их количества.

Наличие раздела «Связанные заметки» не отменяет необходимость размещать ссылки непосредственно в основном тексте.

## **24. Глоссарий**

### **24.1. Общий глоссарий базы знаний**

Основной файл:

```plaintext
Synced/DevOps/Глоссарий.md
```

Он предназначен для централизованного хранения определений технических терминов.

### **24.2. Предварительное определение терминов**

При подготовке новой заметки формировать список терминов для добавления или сверки с глобальным глоссарием.

### **24.3. Запрет дублирования терминов**

Если термин уже существует в общем глоссарии:

- Не создавать второй блок с таким же названием.
- Использовать существующее определение.
- При необходимости предложить дополнение существующего определения.

Нельзя утверждать, что термин отсутствует в глобальном глоссарии, если актуальное содержимое файла не проверено.

### **24.4. Изоляция глобального глоссария**

Внутри определений файла `Глоссарий.md` запрещено использовать ссылки на другие файлы базы знаний.

Допускаются:

- Обычный текст.
- Markdown-форматирование.
- Внутренние якорные ссылки на другие определения самого глоссария.

### **24.5. Ссылки на глоссарий**

Первоначальное правило требует оформлять упоминаемые термины, присутствующие в глобальном глоссарии, как ссылки на соответствующие заголовки.

Например:

```markdown
[[Synced/DevOps/Глоссарий.md#TLS (Transport Layer Security)|TLS]]
```

Применять такие ссылки только при наличии подтверждённого заголовка.

### **24.6. Локальный глоссарий каждой заметки**

После раздела «Связанные заметки» обязательно добавлять:

```markdown
## Глоссарий
```

В него включать наиболее важные термины текущей темы.

Предпочтительный формат, удобный для последующего переноса в глобальный глоссарий:

```markdown
### Namespace (пространство имён)

Механизм Linux, позволяющий изолировать
представление системных ресурсов для группы процессов.

### Cgroups (Control Groups)

Механизм Linux для учёта и ограничения
потребления системных ресурсов группами процессов.
```

Табличный формат также использовался в предыдущих заметках:

| Термин    | Значение                                    |
| --------- | ------------------------------------------- |
| Namespace | Механизм изоляции системных ресурсов        |
| Cgroups   | Механизм управления потреблением ресурсов   |
| Runtime   | Компонент запуска и управления контейнерами |

### **24.7. Требования к определениям**

Определения должны быть:

- Технически точными.
- Понятными.
- Самодостаточными.
- Пригодными для быстрого повторения.
- Свободными от необъяснённых сложных терминов.

Если глобальный глоссарий недоступен для проверки, локальный список следует рассматривать как кандидатов для последующей сверки и переноса, а не как гарантированно новые термины.

## **25. Теги**

### **25.1. Расположение**

Теги всегда размещать в самом конце заметки.

Перед ними обязательно добавлять горизонтальный разделитель:

```markdown
---

#nginx #linux #devops #reverse-proxy #http #web-server
```

Не размещать теги в начале заметки вместо этого блока и не заменять согласованный формат исключительно YAML front matter.

### **25.2. Количество**

Использовать достаточное количество релевантных тегов для удобного поиска заметок.

Ранее отдельно было указано, что тегов можно добавлять больше.

### **25.3. Категории тегов**

Теги могут отражать:

- Название инструмента.
- Тип технологии.
- Операционную систему.
- Протокол.
- Направление администрирования.
- Изучаемый механизм.
- Назначение.
- Безопасность.
- Автоматизацию.
- Диагностику.

Например, для заметки по буферизации Nginx:

```markdown
#nginx #reverse-proxy #http #buffering #performance
#linux #devops #web-server
```

Не добавлять нерелевантные теги ради количества.

## **26. Работа с замечаниями пользователя**

Все последующие замечания пользователя необходимо учитывать не только при исправлении конкретной заметки, но и при подготовке следующих материалов, если замечание относится к общему стилю работы.

Приоритет требований:

1. Новые явные требования пользователя.
2. Утверждённая структура текущего раздела.
3. Общие правила проекта.
4. Ранее использовавшиеся подходы и шаблоны.

Если новое требование противоречит старому, применять новое.

При переработке заметки необходимо:

- Сохранить полезную информацию.
- Устранить причину замечания.
- Дополнить недостающий материал.
- Убрать дублирование.
- Улучшить объяснения.
- Сохранить согласованный формат.
- Не удалять важную информацию без необходимости.

Если запрошено только дополнение, не заменять существующий материал полноценной переработкой.

## **27. Переход между заметками**

Если пользователь пишет:

- «Идём дальше».
- «Дальше».
- «Отлично, продолжаем».

Необходимо:

1. Определить последнюю разобранную тему.
2. Найти следующую заметку в утверждённой структуре.
3. Учесть уже разобранный материал.
4. Подготовить следующую заметку.
5. Предоставить готовый `.md` файл.

Не заставлять пользователя повторно предоставлять всю структуру, если она уже известна.

Не переходить произвольно к другой заметке, нарушая последовательность утверждённого раздела.

# **28. Контрольный список перед выдачей заметки**

Перед предоставлением каждой готовой заметки необходимо проверить следующие требования.

## **Содержание**

- Тема соответствует утверждённому названию.
- Понятно назначение технологии.
- Понятно, какую проблему она решает.
- Объяснены основные механизмы.
- Новые термины раскрыты при первом упоминании.
- Материал полезен для работы и собеседований.
- Нет чрезмерного углубления в низкоуровневые детали.
- Нет необъяснённых профессиональных формулировок.
- Нет ненужного повторения информации.
- Присутствуют практически применимые примеры.

## **Практическая часть**

- Команды синтаксически корректны.
- Объяснены существенные параметры команд.
- Указано место выполнения действий.
- Указаны конфигурационные файлы.
- Не пропущены обязательные шаги.
- Примеры конфигурации согласованы между собой.
- Показаны способы проверки результата.
- Разобраны распространённые ошибки.
- Не используются неоправданно высокие привилегии.
- Независимые методы реализации описаны отдельно.
- Учтены ограничения версий и лицензирования.
- Опасные действия сопровождаются объяснением последствий.

## **Структура и оформление**

- Использована правильная нумерация заголовков.
- Нет искусственного раздела «1. Разбор темы».
- Использованы таблицы там, где они полезны.
- У всех выносок есть заголовки.
- В Bash-командах отсутствует приглашение терминала.
- Mermaid-диаграммы имеют корректный синтаксис.
- Метки Mermaid заключены в двойные кавычки.
- Слишком большие диаграммы разделены.
