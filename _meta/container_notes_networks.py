"""Original Russian Docker networking lecture bodies."""
def populate(add):
    add('N1', r'''
## 1. Контейнерная сеть как набор механизмов

Docker network — управляемая топология endpoint, адресов, маршрутов и правил соединения. В обычном Linux bridge-сценарии контейнер имеет свой network namespace, интерфейс и route table. Пара veth связывает его с Linux bridge хоста. Драйвер Engine организует подключение; IPAM выделяет адреса. Это не отдельная виртуальная машина и не прикладной reverse proxy.

[[F3|Namespaces]] объясняют изоляцию стека Linux. Namespace сети не изолирует все остальные ресурсы, а адрес контейнера не является его устойчивой идентичностью. После пересоздания адрес может измениться, даже если service name прежнее.

## 2. Путь пакета в bridge

```mermaid
flowchart LR
    P["Процесс контейнера"] --> E["eth0 в netns"]
    E --> V["veth на хосте"]
    V --> B["Linux bridge"]
    B --> C["Другой endpoint той же сети"]
    B --> R["Routing и firewall хоста"]
    R --> U["Внешняя сеть"]
```

Внутрисетевой трафик и выход через хост имеют разные пути. Для обычного private IPv4 bridge внешний выход часто использует masquerade/SNAT. Вход к published port обычно использует DNAT/forwarding, но userland proxy и иные gateway modes могут менять детали. Нельзя сводить все сети Docker к одному правилу NAT.

## 3. Control plane и data plane

Control plane создаёт сеть, endpoint, IP и правила. Data plane передаёт пакеты через ядро, bridge, routes и firewall. `docker network inspect` описывает модель Engine; `ip`, `ss`, firewall counters и packet capture показывают фактическую передачу. Если network существует, это ещё не доказывает, что приложение слушает нужный port.

| Объект | Роль | Где искать |
|---|---|---|
| Network | Топология и driver | `docker network inspect` |
| Endpoint | Подключение контейнера к сети | NetworkSettings, Containers |
| IPAM pool | Выделение subnet/address | IPAM в inspect |
| Route | Выбор следующего перехода | `ip route` нужного namespace |
| DNS | Имя → адрес | resolv.conf, embedded DNS |
| Published port | Внешняя точка входа | `docker port`, HostConfig |

## 4. Namespace и localhost

`127.0.0.1` в контейнере относится к нему самому; адрес loopback хоста находится в другом namespace. Поэтому API не подключается к соседнему Redis через localhost. В Compose используют `cache:6379`. Для доступа к хосту Docker Desktop предоставляет `host.docker.internal`; на Linux такой адрес не следует предполагать автоматически, можно осознанно настроить host-gateway mapping с поддержкой Engine и firewall.

Приложение, слушающее только 127.0.0.1 внутри bridge-container, недоступно через его eth0 даже при `-p`. Для входящих запросов слушают нужный интерфейс, например 0.0.0.0:8080, а внешнюю область доступа ограничивают публикацией и firewall.

## 5. Несколько сетей и маршруты

Контейнер может иметь несколько endpoint. Это удобно для frontend/backend разделения, но добавляет выбор default gateway и риск обхода ожидаемого маршрута. Нельзя полагаться на порядок перечисления сетей как на универсальный приоритет. Gateway priority и его поддержка зависят от Engine/Compose версии; фактические routes проверяют внутри namespace.

Subnet Docker не должен пересекаться с LAN, VPN, корпоративными маршрутами и другими container pools. Симптом пересечения — «одни адреса доступны, другие внезапно локальные». Менять pools действующего daemon без учёта существующих сетей нельзя: изменение defaults не переписывает автоматически все созданные endpoints.

## 6. Различия платформ

На Linux Engine bridge живёт на Linux-хосте. Docker Desktop размещает Linux containers в VM, поэтому docker0 не обязан быть интерфейсом Windows/macOS. Host networking, опубликованные порты, capture и source IP имеют платформенные особенности. Rootless добавляет собственный userspace networking; прямой перенос host firewall рецепта может быть неверным.

Начальная безопасная диагностика: `docker info`, `docker network ls`, `docker network inspect <name>`, inspect контейнера и проверка конкретного запроса. Драйверы сравниваются в [[N2|bridge/host/none]] и [[N5|overlay/macvlan/ipvlan]], а последовательность расследования — в [[N7|troubleshooting]].
''', '''Чем network namespace отличается от Docker network?
Как veth связывает контейнер и bridge?
Почему localhost соседнего сервиса не существует?
Почему существующий endpoint не доказывает готовность приложения?
Как VPN может конфликтовать с IPAM?''',
    'Сеть Docker опирается на namespace, endpoints и механизмы хоста.|Control plane и передача пакетов проверяются отдельно.|Платформа и driver определяют реальную топологию.',
    '''veth::Парный виртуальный Ethernet-интерфейс Linux.
IPAM::Управление выделением IP-адресов и подсетей.
Data plane::Механизмы фактической передачи трафика.
Endpoint::Подключение контейнера к конкретной сети.''','F3 N2 N3 N4 N7')

    add('N2', r'''
## 1. Три разных режима

| Режим | Network namespace | Типичное применение | Главный компромисс |
|---|---|---|---|
| Bridge | Отдельный | Обычные single-host сервисы | Нужны маршруты/публикация для внешнего доступа |
| Host | Общий с хостом Engine | Особые требования к сетевому пути | Потеря сетевой изоляции, конфликты портов |
| None | Отдельный, без обычного внешнего подключения | Задача без сети | Нет стандартного DNS и выхода |

Имена встроенных сетей не отражают все детали: `bridge` — default bridge, а созданная пользователем сеть с driver bridge имеет удобнее DNS и управляемую область участников. `host` не делает процесс хостовым по PID/mount namespace автоматически, но даёт общий сетевой стек.

## 2. User-defined bridge

На учебном Linux Engine из Bash, с незанятыми именами:

```bash
docker network create kb-bridge
docker run -d --name kb-web --network kb-bridge nginx:1.28-alpine
docker run --rm --network kb-bridge alpine:3.21 \
  wget -qO- http://kb-web:80/
docker network inspect kb-bridge
```

Ожидается HTML nginx. Публикации на хост нет, но два участника одной сети могут соединяться по container port. Default bridge не предоставляет тот же удобный автоматический DNS по именам обычных контейнеров; legacy `--link` не нужен в новом проекте. Имена и aliases предпочтительнее ручного `/etc/hosts`.

```bash
docker stop kb-web
docker rm kb-web
docker network rm kb-bridge
```

Удаление сети требует отсутствия подключённых endpoints. В отличие от broad prune, эта последовательность затрагивает только демонстрационные объекты.

## 3. Host networking

На Linux Engine процесс с `--network host` слушает порты непосредственно в host network namespace. `-p` не нужен и не даёт прежней изоляции; конфликт с сервисом хоста приводит к bind failure. Встроенные имена других bridge networks также не появляются автоматически.

Отдельный тест при свободном loopback port 18081:

```bash
docker run -d --name kb-host-net --network host \
  alpine:3.21 sh -c 'mkdir -p /www; echo host-demo > /www/index.html; exec httpd -f -p 127.0.0.1:18081 -h /www'
curl --fail http://127.0.0.1:18081/
docker stop kb-host-net
docker rm kb-host-net
```

Ожидается `host-demo`. Сервер специально привязан к loopback, чтобы не публиковать демонстрацию на всех интерфейсах. Host mode имеет отдельную поддержку/настройку в некоторых версиях Docker Desktop, а rootless может реализовывать иной namespace boundary; пример предназначен для rootful Linux Engine. Использование host ради устранения DNS-проблемы скрывает причину и расширяет доступ.

## 4. None

```bash
docker run --rm --network none alpine:3.21 ip addr show
```

Ожидается loopback и отсутствие обычного eth0 с внешним маршрутом. Режим полезен для офлайн-обработки локального файла, если приложение не требует сети. Он не запрещает доступ к хостовым файлам, переданным через mounts, и не изолирует ядро от опасного workload.

`none` нельзя воспринимать как доказательство общей безопасности: Docker socket, host paths и capabilities могут давать альтернативные полномочия. Образы тоже надо сначала получить через daemon, чей сетевой доступ не совпадает с сетью будущего контейнера.

## 5. Выбор и проверка

Для обычного приложения выбирают user-defined bridge с минимальными публикациями. Host используют по измеренной необходимости и после review портов/firewall; none — для действительно офлайн-задачи. Оценивают latency, throughput, source IP и эксплуатационную сложность, а не только теоретическое число hops.

`docker inspect --format '{{.HostConfig.NetworkMode}}' <container>` показывает выбранный режим, а `ss` в соответствующем namespace подтверждает listener. Не следует диагностировать bridge-топологию командами Windows host так, будто Linux VM отсутствует.
''', '''Почему user-defined bridge удобнее встроенного bridge?
Нужен ли -p при host networking?
Какая изоляция остаётся и теряется при host?
Почему none не защищает от опасных mounts?
Почему pull image не зависит от сети будущего контейнера?''',
    'Режимы отличаются namespace и областью доступа.|Bridge предоставляет обычную управляемую топологию приложения.|Host и none применяют по конкретным требованиям и проверяют на нужной платформе.',
    '''Host networking::Использование контейнером сетевого namespace хоста Engine.
Default bridge::Встроенная сеть bridge, создаваемая Engine.
Listener::Сокет процесса, ожидающий входящие соединения.
Network mode::Выбранная модель подключения контейнера к сети.''','N1 N3 N4 D9')

    add('N3', r'''
## 1. Сеть как область имён

В user-defined network Docker предоставляет обнаружение участников по именам и aliases. Имя относится к endpoint определённой сети, а не ко всему интернету или всем проектам. DNS отделяет адрес клиента от изменяемого IP контейнера. В Compose сервис получает имя из модели; не требуется фиксировать container_name.

В Linux-контейнере user-defined сети `/etc/resolv.conf` часто указывает embedded resolver 127.0.0.11. Не следует вручную переписывать этот файл как постоянную настройку: Engine формирует его на основе network configuration. Внешние DNS-запросы пересылаются согласно настройкам daemon/контейнера; корпоративный split DNS и VPN требуют отдельной проверки.

## 2. Полный пример имени и alias

На учебном Engine из Bash:

```bash
docker network create kb-dns
docker run -d --name kb-dns-web --network kb-dns \
  --network-alias web nginx:1.28-alpine
docker run --rm --network kb-dns alpine:3.21 nslookup web
docker run --rm --network kb-dns alpine:3.21 wget -qO- http://web:80/
docker network inspect kb-dns
```

Сначала ожидается DNS-ответ с адресом endpoint, затем HTML. Alias `web` удобен для клиента и не зависит от имени контейнера. DNS success проверяет только разрешение, HTTP — ещё transport и приложение. `ping` может быть запрещён или отсутствовать; его неуспех не доказывает отказ HTTP.

## 3. Подключение к нескольким сетям

`docker network connect <network> <container>` добавляет endpoint к работающему контейнеру; `disconnect` удаляет его и может разорвать активные соединения. Эти изменения сохраняют в декларативной модели, иначе пересоздание их потеряет. Для Compose ручное connect часто становится конфигурационным drift.

Сервис, включённый в edge и backend, имеет адрес в каждой сети. Его aliases и маршруты рассматривают по endpoint. Клиент на edge не получает автоматически доступ к cache только потому, что API имеет вторую сеть; однако скомпрометированный API способен обращаться туда от своего имени.

## 4. Пересоздание и кэш DNS

После пересоздания имя может указывать на новый IP, старое TCP-соединение разрывается. Клиент должен переподключиться и при необходимости повторить DNS lookup. Долгий собственный cache приложения или connection pool с плохим recovery делает устойчивое имя бесполезным.

Несколько адресов в DNS не дают полноценного application load balancing: нужны корректные retries, health awareness и политика соединений. Нельзя обещать порядок адресов, session affinity или равномерность нагрузки только по наличию общего alias.

## 5. Диагностика по уровням

Проверяют участие обоих endpoints в одной сети, правильное имя и port. Затем внутри клиента смотрят resolv.conf и DNS answer, после — TCP/HTTP. Если внешний адрес не разрешается, но service name работает, исследуют upstream resolver, proxy и VPN. Если DNS answer есть, а TCP timeout, переходят к routes/firewall/listener.

```bash
docker run --rm --network kb-dns alpine:3.21 cat /etc/resolv.conf
docker inspect --format '{{json .NetworkSettings.Networks}}' kb-dns-web
docker logs --tail 20 kb-dns-web
```

Диагностический контейнер должен использовать разрешённый image, те же сети и близкие условия; добавление ему лишних прав исказит проверку. На slim/distroless приложении отсутствие nslookup не означает отсутствие DNS — можно использовать предусмотренный приложением resolver или отдельный временный probe.

## 6. Cleanup и долгосрочная модель

```bash
docker stop kb-dns-web
docker rm kb-dns-web
docker network rm kb-dns
```

Для повторяемой эксплуатации сеть и aliases описывают в [[C3|Compose]], а host публикации разбирают отдельно в [[N4|NAT и маршрутизации]]. Служебный DNS не заменяет authentication и TLS: злоумышленник с разрешённым endpoint в общей сети может обращаться к сервисам, если приложение их не защищает.
''', '''В какой области действует network alias?
Что проверяет nslookup и чего он не проверяет?
Почему клиент должен переподключаться после recreate?
Почему общий alias не гарантирует балансировку приложения?
Что означает работающий service DNS при неработающем внешнем DNS?''',
    'User-defined DNS предоставляет имена внутри конкретной сети.|Пересоздание сохраняет логическое имя, но меняет соединения и адреса.|Диагностика отделяет resolution от transport и приложения.',
    '''Embedded DNS::Встроенный resolver Docker для контейнерных сетей.
Split DNS::Разные ответы/маршруты разрешения для внутренних и внешних доменов.
Connection pool::Набор повторно используемых соединений приложения.
Configuration drift::Расхождение фактических ручных изменений с декларативной моделью.''','N1 N2 N4 C3 C5')

    add('N4', r'''
## 1. Контейнерный порт и опубликованный порт

Container port относится к listener внутри контейнера. Published port — внешняя точка входа Engine. Запись `127.0.0.1:18080:80/tcp` связывает адрес/порт хоста с TCP port 80 контейнера; одинаковые числа не обязательны. UDP публикуют отдельно. `EXPOSE` в образе не выполняет публикацию и не является ACL.

Без host IP публикация обычно открывается на широком наборе интерфейсов IPv4/IPv6. Для локальной демонстрации указывают loopback явно. В Docker Engine до 28.0.0 известны ограничения localhost-публикации, допускавшие доступ из того же L2-сегмента; при таких версиях проверяют обновление и дополнительную защиту. Версию определяют на daemon, а не только CLI.

## 2. Проверяемый пример

На rootful Linux Engine с незанятым port 18080:

```bash
docker run -d --name kb-published \
  -p 127.0.0.1:18080:80/tcp nginx:1.28-alpine
docker port kb-published
curl --fail http://127.0.0.1:18080/
docker inspect --format '{{json .NetworkSettings.Ports}}' kb-published
```

Ожидается HTML и mapping 80/tcp → 127.0.0.1:18080. С другого хоста сервис не должен быть доступен через внешний IP при таком loopback mapping в поддерживаемом окружении; это проверяют отдельным внешним запросом. Наличие listener в `ss` не всегда отражает все kernel NAT mappings, поэтому `ss` не заменяет inspect/firewall counters.

## 3. NAT и conntrack

В типичном IPv4 bridge входящий пакет на published port проходит DNAT к container IP/port, затем forwarding rules и bridge. Ответ возвращается с обратным преобразованием. Исходящий private трафик может использовать SNAT/masquerade. Conntrack хранит состояние потоков и помогает сопоставлять обратные пакеты.

```mermaid
flowchart LR
    A["Клиент: host:18080"] --> B["DNAT и forwarding"]
    B --> C["container:80"]
    C --> D["Ответ и reverse NAT"]
    D --> A
```

Это концептуальный путь обычного NAT mode. Локальный трафик хоста, userland proxy, IPv6 и routed gateway могут иметь отличия. При захвате пакетов на разных интерфейсах видны разные адреса до/после преобразования; это не обязательно подмена приложения.

## 4. Маршрутизация без привычного NAT

Docker bridge поддерживает разные gateway modes, например nat и routed в соответствующих версиях. В routed mode клиенту нужен маршрут к container subnet, а опубликованный port может не иметь привычного HostPort для данной адресной семьи. Нельзя использовать правило «контейнер недоступен без host port» как универсальное описание всех конфигураций.

Direct routing требует согласования upstream routes и firewall; private адрес сам по себе не является политикой доступа. Если контейнер имеет глобальный IPv6, его доступность рассматривают отдельно от IPv4 NAT. На Desktop реальный data path дополнительно проходит VM/port forwarding.

## 5. Firewall и область проверки

Docker создаёт правила для своих сетей. Для iptables backend операторские ограничения часто размещают в предусмотренной `DOCKER-USER` цепочке; пакет там уже может иметь DNAT destination, поэтому matching исходного destination требует понимания conntrack. Для nftables другой механизм и приоритеты chains, нельзя переносить `iptables -I DOCKER-USER` буквально.

Не отключают управление firewall Docker без полноценной замены: это может нарушить connectivity или открыть сети. UFW INPUT policy не обязана фильтровать forwarded published packets. Для конкретной политики делают backend-specific review и проверку с разрешённого и запрещённого адресов. Общие команды сброса правил в конспекте не нужны.

## 6. Причины отказов и cleanup

`port is already allocated` означает конфликт host binding; ищут владельца, а не убивают случайный процесс. Connection refused часто указывает на отсутствие listener/неверный адрес. Timeout — возможный drop, route или недоступный узел. HTTP 503 — ответ приложения, transport уже прошёл.

После теста выполняют `docker stop kb-published` и `docker rm kb-published`. Для общей схемы proxy → API публикуют только ingress, а внутренние сервисы общаются по network DNS. Дополнительный host mapping backend обычно увеличивает поверхность доступа без необходимости.
''', '''Чем 18080 отличается от 80 в mapping?
Почему EXPOSE не является firewall?
Как DNAT влияет на диагностику адресов?
Почему DOCKER-USER не универсален для nftables?
Чем timeout отличается от HTTP 503 по границе отказа?''',
    'Публикация задаёт конкретный внешний адрес, порт и протокол.|NAT, routing и firewall определяют фактическую достижимость.|Проверка с внешнего клиента подтверждает область доступа.',
    '''DNAT::Изменение адреса/порта назначения пакета.
SNAT::Изменение адреса источника пакета.
Conntrack::Отслеживание состояния сетевых потоков ядром.
Gateway mode::Режим обработки внешней связности контейнерной подсети.''','N1 N2 N6 N7 C3')

    add('N5', r'''
## 1. Когда bridge недостаточно

Overlay объединяет endpoints разных Docker-хостов через логическую сеть поверх физической. Macvlan помещает контейнер в L2-сегмент с отдельным MAC. IPvlan использует общий MAC parent interface и разные IP, поддерживая L2/L3 варианты. Это разные способы интеграции, а не уровни «мощности» одного драйвера.

| Driver | Область | Требует от инфраструктуры | Типичный риск |
|---|---|---|---|
| Overlay | Несколько узлов | Swarm membership и межузловой transport | MTU, firewall, encapsulation |
| Macvlan | Подключение к L2/VLAN | Разрешение нескольких MAC на порту, IPAM | MAC limits, конфликт адресов |
| IPvlan L2 | L2 с общим parent MAC | Согласованный subnet/gateway | Ограничения host reachability |
| IPvlan L3 | Маршрутизируемые container subnets | Распространение upstream routes | Отсутствующий обратный маршрут |

## 2. Overlay: control и data plane

Docker overlay связан со Swarm control plane, даже если в attachable сети запускают standalone containers. `docker compose up` на нескольких независимых Engine не создаёт общий overlay автоматически. Swarm обеспечивает membership и распространение сетевого состояния; VXLAN инкапсулирует data traffic.

```mermaid
flowchart LR
    A["Контейнер A, узел 1"] --> B["VXLAN encapsulation"]
    B --> C["Underlay: сеть между узлами"]
    C --> D["Decapsulation, узел 2"]
    D --> E["Контейнер B"]
```

Внутренний пакет переносится внутри внешнего, поэтому MTU и доступность underlay влияют на overlay. Доступность control plane не доказывает прохождение data plane. Обычный VXLAN сам по себе не шифрует трафик; опция encryption требует поддержки платформы и оценки накладных расходов. Защита control plane не означает автоматического шифрования application payload.

## 3. Согласованный сценарий overlay

Следующий фрагмент предназначен только для **уже подготовленного учебного Swarm** из двух Linux-хостов. На manager существует membership обоих узлов; между ними разрешены требуемые порты: обычно TCP 2377 для manager control, TCP/UDP 7946 для node communication и UDP 4789 для data path, если defaults не изменены. Эти порты не открывают всему интернету. Инициализация production Swarm здесь не подразумевается.

На manager:

```bash
docker node ls
docker network create --driver overlay --attachable kb-overlay
docker run -d --name kb-overlay-web --network kb-overlay nginx:1.28-alpine
```

На втором участнике того же Swarm:

```bash
docker run --rm --network kb-overlay alpine:3.21 wget -qO- http://kb-overlay-web:80/
```

Ожидается HTML между разными узлами. `--attachable` разрешает присоединение standalone containers, а не только services. После теста на первом узле останавливают/удаляют `kb-overlay-web`, затем на manager удаляют `kb-overlay`. Swarm membership при cleanup не меняют. Если network не находится на worker до использования, учитывают распределённое создание; не создают одноимённую несвязанную bridge вместо overlay.

## 4. Macvlan и внешняя LAN

Macvlan полезен для legacy-сервисов, которым нужен собственный L2/IP облик. Контейнер получает адрес из согласованной LAN/VLAN, и порт может быть доступен напрямую без обычного `-p`. Host↔macvlan child связь имеет ограничения ядра; при необходимости проектируют отдельный host-side interface/route или дополнительную сеть, а не объявляют весь driver неисправным.

Безопасный шаблон создания требует **реально выделенных** оператором параметров и свободного диапазона, исключённого из DHCP:

```bash
: "${PARENT_IF:?set approved physical or VLAN interface}"
: "${LAN_SUBNET:?set approved subnet CIDR}"
: "${LAN_GATEWAY:?set real gateway}"
: "${CONTAINER_RANGE:?set reserved non-DHCP CIDR range}"
docker network create -d macvlan \
  --subnet "$LAN_SUBNET" --gateway "$LAN_GATEWAY" \
  --ip-range "$CONTAINER_RANGE" -o parent="$PARENT_IF" kb-macvlan
```

Это не готовые параметры пользовательской LAN. Учитывают switch port security, VLAN trunk/access, promiscuous/multiple-MAC ограничения гипервизора и требования облака. Многие managed/cloud сети такую модель не допускают. Не используют произвольный «свободный на вид» IP.

## 5. IPvlan и маршруты

IPvlan L2 уменьшает число MAC на parent, но адреса всё равно должны быть согласованы. L3 использует отдельные подсети и маршрутизацию без обычного L2 broadcast/multicast поведения. Upstream router должен знать route к container subnet через нужный host; сам Docker не распространяет эти маршруты по всей сети.

Проверяют прямой и обратный маршрут, policy routing, firewall и source address. Общий parent не создаёт автоматически нужную изоляцию между подсетями. Выбор L3 требует участия сетевого администратора, а не только флага `ipvlan_mode=l3`.

## 6. Критерий выбора

Для single-host приложения обычно достаточно user-defined bridge. Overlay применяют для согласованной межузловой среды; macvlan/ipvlan — для конкретной интеграции с сетью. Перед внедрением измеряют MTU, throughput, source IP, отказ одного узла и доступ для мониторинга. Усложнение драйвера без необходимости добавляет новые failure modes и зависимость от underlay.
''', '''Почему overlay требует Swarm membership?
Почему VXLAN не равен шифрованию?
Какие требования macvlan предъявляет switch и DHCP?
Что должен знать upstream router при IPvlan L3?
Почему здоровый control plane не доказывает рабочий data plane?''',
    'Overlay, macvlan и ipvlan решают разные топологические задачи.|Межузловая сеть зависит от underlay, MTU и firewall.|Интеграция с LAN требует согласованного IPAM и маршрутов.',
    '''VXLAN::Инкапсуляция L2-трафика поверх IP/UDP.
Underlay::Физическая или базовая IP-сеть для переноса overlay.
Macvlan::Драйвер с отдельным MAC для контейнерного интерфейса.
IPvlan::Драйвер с общим parent MAC и разделением по IP/режиму маршрутизации.''','N1 N2 N4 N6 N7')

    add('N6', r'''
## 1. IPv6 — отдельная адресная семья

Dual stack означает наличие IPv4 и IPv6, но не гарантирует одинаковые routes, firewall или публикацию. Клиент может выбирать AAAA и IPv6 первым, поэтому исправный IPv4 не исключает ошибку пользователя. Глобальный IPv6 способен маршрутизироваться напрямую; отсутствие IPv4 port mapping не доказывает недоступность сервиса по IPv6.

Сначала определяют поддержку ядра/Engine, адресный план, routes upstream и политику доступа. ULA годятся для внутренней адресации, но не являются автоматически интернет-маршрутизируемыми. Link-local адреса имеют область интерфейса; их нельзя использовать как глобальную идентичность сервиса.

## 2. Учебная dual-stack bridge

На отдельном Linux Engine с доступным IPv6 и отсутствием пересечения выбранной **учебной ULA** подсети:

```bash
docker network create --driver bridge --ipv6 \
  --subnet fd42:6b62:100::/64 kb-dual
docker network inspect kb-dual
docker run -d --name kb-v6-web --network kb-dual nginx:1.28-alpine
docker run --rm --network kb-dual alpine:3.21 nslookup kb-v6-web
docker run --rm --network kb-dual alpine:3.21 wget -qO- http://kb-v6-web/
```

Engine выделяет IPv4 pool автоматически и использует заданный IPv6 pool. DNS может вернуть обе семьи. Последний wget подтверждает доступность имени, но **не доказывает, что был выбран IPv6**. Для проверки IPv6 отдельно получают адрес через inspect, затем используют клиент с явным IPv6 address/family. Например на Linux Engine host с доступным route:

```bash
docker inspect --format '{{json .NetworkSettings.Networks}}' kb-v6-web
container_v6="$(docker inspect --format '{{(index .NetworkSettings.Networks "kb-dual").GlobalIPv6Address}}' kb-v6-web)"
test -n "$container_v6"
curl -g -6 --fail "http://[$container_v6]/"
```

`-6` требует IPv6, квадратные скобки отделяют адрес от порта, `-g` отключает globbing URL в curl. Ожидается HTML nginx именно по IPv6. Для проверки из контейнера можно использовать разрешённый диагностический image с curl и `-6`. В Desktop прямой host route к VM subnet может отсутствовать, тогда выбирают проверку из той же сети.

## 3. Публикация и routes

При IPv6 bind адрес записывают в квадратных скобках, например `-p '[::1]:18080:80'` для host loopback. Нужно проверить фактические `NetworkSettings.Ports`, listener и запрос `curl -6`. Сочетание IPv6 host binding и IPv4-only container может зависеть от userland proxy и настроек Engine; нельзя выводить семью container traffic только из адреса клиента.

Bridge gateway modes nat/routed определяют обработку IPv6. В routed mode нужен маршрут к container subnet и корректный firewall; HostPort не всегда используется привычным образом. Изменение daemon IPv6 defaults и default bridge — отдельная операция с restart и влиянием на workload, поэтому для демонстрации используется отдельная user-defined network.

## 4. MTU, ICMPv6 и большие пакеты

**MTU** ограничивает размер пакета на link. Overlay, VPN и tunneling уменьшают доступный payload. Симптом неверного MTU: handshake и короткие ответы проходят, большие передачи зависают. Исследуют path MTU, captures и сообщения об ограничении размера, а не сразу уменьшают MTU на всех интерфейсах.

ICMPv6 участвует в Neighbor Discovery и Path MTU Discovery; blanket drop ломает сеть. Правила должны соответствовать требованиям безопасности, но разрешать нужные управляющие сообщения. NAT не является заменой firewall, а отсутствие NAT не означает отсутствие защиты.

## 5. Ограничения масштаба

Учитывают число endpoints, routes, соседей, conntrack entries, ephemeral ports и DNS QPS. Нагрузка множества коротких соединений отличается от нескольких длительных. `too many open files` — лимит descriptors процесса, не обязательно сеть Docker. Исчерпание conntrack на хосте затрагивает несколько приложений одновременно.

Rootless userspace networking и Desktop VM могут иметь собственные ограничения throughput, MTU и source IP. Параметры меняют после измерения на нужном data path. Универсального «ускоряющего sysctl» для всех контейнеров нет.

## 6. Завершение проверки

Останавливают/удаляют `kb-v6-web`, затем `docker network rm kb-dual`. Для production отдельно проверяют IPv4 и IPv6 с разрешённого/запрещённого клиента, DNS A/AAAA, возвратный маршрут и внешний monitoring. Сетевая политика должна охватывать обе семьи, иначе IPv6 становится неучтённым входом.
''', '''Почему успешный wget по имени не доказывает IPv6?
Чем ULA отличается от глобального маршрутизируемого адреса?
Почему blanket drop ICMPv6 опасен?
Как MTU проявляется при коротких и больших запросах?
Почему firewall IPv4 не закрывает автоматически IPv6?''',
    'Dual stack проверяется отдельно для каждой адресной семьи.|IPv6 routing и gateway mode влияют на внешнюю доступность.|MTU и системные лимиты диагностируют по фактическому пути.',
    '''ULA::IPv6-адреса локального использования из пространства fc00::/7.
MTU::Максимальный размер пакета на конкретном link.
Neighbor Discovery::Механизм обнаружения соседей и routers в IPv6.
PMTUD::Определение максимального размера пакета на пути.''','N1 N4 N5 N7')

    add('N7', r'''
## 1. Защищаем конкретный путь запроса

Определяют источник, destination, адресную семью, port, protocol и ожидаемый результат. «Сеть не работает» может означать DNS timeout, TCP reset, TLS trust failure или HTTP 503. Каждая ошибка указывает на другую границу. Сначала собирают read-only факты; перезапуск daemon или отключение firewall меняет сразу много условий.

Для [[C2|Compose-примера]] путь: host 127.0.0.1:8080 → api:8080 → cache:6379. API может быть доступен, но отвечать 503 при недоступном Redis. Это отличается от невозможности установить TCP-соединение с API.

## 2. Последовательность DNS → TCP → приложение

Из каталога работающего примера:

```bash
docker context show
docker compose ps
docker compose logs --tail 100 api cache
docker compose exec -T api python -c 'import socket; print(socket.getaddrinfo("cache", 6379))'
docker compose exec -T api python -c 'import socket; s=socket.create_connection(("cache",6379),2); print(s.getpeername()); s.close()'
docker compose exec -T cache redis-cli ping
curl --verbose --max-time 5 http://127.0.0.1:8080/ready
```

DNS answer доказывает разрешение, connect — доступность TCP listener, Redis PING — часть протокола, curl `/ready` — прикладной путь. TLS handshake/auth в другом приложении проверяют отдельно. Port меняют согласно API_PORT. Диагностические команды не должны выводить реальные credentials.

## 3. Топология и listener

```bash
api_id="$(docker compose ps -q api)"
test -n "$api_id"
docker inspect --format '{{json .NetworkSettings.Networks}}' "$api_id"
docker inspect --format '{{json .NetworkSettings.Ports}}' "$api_id"
docker network ls --filter label=com.docker.compose.project=kb-stack
```

Проверяют общую backend-сеть, адрес cache, привязку API к 0.0.0.0 внутри контейнера и host mapping. Если image не содержит `ss`, это не повод ставить package manager в running production container: используют штатные app diagnostics или разрешённый отдельный probe.

На Linux `nsenter` в network namespace требует host privilege и корректного PID; неверный PID или Desktop VM делает такой тест вводящим в заблуждение. Shared network namespace диагностического контейнера также даёт доступ к внутренним listeners, поэтому его запуск ограничивают и удаляют после проверки.

## 4. Firewall без разрушения правил

Определяют фактический backend Docker и версию. `iptables-save`, `nft list ruleset`, `ip route`, `ip -6 route` читают состояние, но вывод может содержать внутреннюю топологию. При iptables учитывают forwarding и DOCKER-USER, при nftables — соответствующие tables/chains/priorities. Не flush-ят rules и не устанавливают policy ACCEPT как стандартную диагностику.

Если host curl работает, а внешний клиент нет, проверяют bind address, upstream firewall/security group, routes и return path. Если доступ есть у запрещённого клиента, проверяют реальный forwarding path, а не только INPUT chain. На Engine до 28 loopback mapping требует учёта известного L2 ограничения. IPv6 проверяют отдельно.

## 5. Типовые симптомы

| Симптом | Где искать | Что подтвердить |
|---|---|---|
| Name not found | Network membership, alias, resolver | Ответ DNS именно из клиента |
| Connection refused | Нет listener, неверный port/interface | Состояние процесса и bind |
| Timeout | Drop, route, узел, перегрузка | Пакет и ответ на каждой границе |
| TLS unknown CA | Trust store, hostname, chain, time | Сертификат и доверенную CA |
| HTTP 503 | Приложение/зависимость | Logs, readiness и backend |
| Большие ответы зависают | MTU/PMTUD | Размеры пакетов и ICMP |
| После VPN пропал диапазон | Пересечение subnets/routes | Route selection и IPAM |

Packet capture ограничивают нужным интерфейсом, host/port и коротким периодом. Payload может содержать секреты; archive не публикуют без очистки. Captures до/после NAT сопоставляют по tuple и времени, а не ожидают одинаковых адресов на каждом интерфейсе.

## 6. Политика доступа и доказательство исправления

Сетевое разделение дополняют auth, TLS, минимальными published ports и ограничением socket/host namespaces. Общая bridge-сеть не обеспечивает Kubernetes-подобную NetworkPolicy автоматически. `internal` не запрещает взаимодействие всех её участников и не нейтрализует dual-homed compromised service.

После исправления повторяют разрешённый запрос, запрещённый запрос и проверку IPv4/IPv6 в фактической среде. Записывают подтверждённую причину и постоянное изменение в manifest, чтобы пересоздание не вернуло ошибку. Дополнительная проверка внешнего monitoring показывает, что решение наблюдаемо, а не только работает из административного shell.
''', '''Как разделить DNS failure, TCP timeout и HTTP 503?
Почему отключение firewall мешает доказать причину?
Что проверить при работающем host curl и отказе извне?
Почему dual-homed service ослабляет простое разделение сетей?
Какие проверки подтверждают исправление политики доступа?''',
    'Диагностика движется по конкретному пути и протоколу.|Firewall анализируют с учётом backend, NAT и адресной семьи.|Результат подтверждают разрешёнными и запрещёнными запросами.',
    '''Tuple::Набор адресов, портов и протокола, идентифицирующий поток.
Return path::Обратный маршрут ответа к источнику.
Dual-homed service::Сервис, подключённый к двум сетям.
Network policy::Явная политика разрешённого сетевого взаимодействия.''','N1 N3 N4 N6 C8 D13')
