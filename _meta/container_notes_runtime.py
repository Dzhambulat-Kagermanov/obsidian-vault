"""Original Russian containerd and CRI lecture bodies."""
def populate(add):
    add('R1', r'''
## 1. Место containerd в стеке

containerd — долгоживущий сервис управления жизненным циклом контейнеров: images, content, snapshots, metadata и tasks. Он предоставляет gRPC API клиентам и вызывает низкоуровневые runtimes через shims. Это не синоним runc и не готовый multi-node scheduler. [[F8|Общая эволюция runtime]] объясняет, почему Kubernetes может использовать containerd без Docker Engine.

```mermaid
flowchart TB
    A["Kubelet через CRI или native API client"] --> B["containerd и plugins"]
    B --> C["Content store и metadata"]
    B --> D["Snapshotter: rootfs"]
    B --> E["Runtime v2 shim"]
    E --> F["OCI runtime: runc"]
    F --> G["Процесс и механизмы Linux"]
```

CRI — один из входных интерфейсов в containerd. Native client, например ctr, может обходить CRI и потому видеть/создавать объекты иначе. Общий binary не означает общую модель владения workload.

## 2. Content store, images и snapshots

Content store хранит blobs по digest: manifests/indexes, configs и compressed layers. Image metadata связывает понятное имя с содержимым. Snapshotter подготавливает файловую систему для контейнера: распакованные слои, read-only snapshots и writable слой. Overlayfs snapshotter использует механизмы OverlayFS, но это не то же имя конфигурации, что Docker legacy overlay2 storage driver.

Pull и unpack различаются: blob может быть скачан, но snapshot ещё не готов или не поддерживается выбранной файловой системой. Несколько images могут разделять content; удаление одной ссылки не гарантирует немедленного освобождения всех bytes. GC удаляет только недостижимое по графу ссылок и leases содержимое, а не произвольные «старые каталоги».

## 3. Container metadata и task

**Container** в native API — объект конфигурации, связанный с image/snapshot/spec. **Task** — выполняющийся процесс и его runtime lifecycle. Container может существовать без running task. Удаление metadata при живом процессе или ручная работа в чужом namespace нарушает ожидания управляющей системы.

Shim управляет связью с процессом, I/O и exit state, позволяя отделить жизнь процесса от одного кратковременного вызова OCI runtime. runc обычно выполняет create/start/kill/delete, а не остаётся главным daemon на всё время работы. Точное поведение восстановления после restart containerd зависит от версии, shim и состояния хоста; это не гарантия HA.

## 4. Namespaces containerd

Metadata namespace, например `default`, `moby` или `k8s.io`, разделяет представления объектов в API. Он **не является Linux namespace** и не предоставляет самостоятельную сильную границу безопасности для недоверенных арендаторов. Администратор socket может выбирать namespace. Content может разделяться между namespaces при соответствующих references.

```bash
sudo ctr namespaces list
sudo ctr --namespace k8s.io containers list
sudo ctr --namespace k8s.io tasks list
```

Команды только читают данные на Linux-хосте с установленным containerd и разрешённым socket. Пустой `default` не доказывает отсутствие Kubernetes workload. Docker может использовать свой управляемый instance/socket containerd; системный `/run/containerd/containerd.sock` не обязан быть тем же daemon.

## 5. Plugins и конфигурация

Plugins реализуют snapshotters, content/metadata services, runtimes и CRI integration. Plugin может быть скомпилирован, но не загрузиться из-за config или среды. `sudo ctr plugins ls` показывает status и ошибки; некоторые неподходящие snapshotters могут иметь ожидаемый skip. Важен health именно нужного пути, а не требование, чтобы все возможные plugins были активны.

В containerd 2.x CRI конфигурация разделена между runtime/images plugin IDs. Старый пример с `io.containerd.grpc.v1.cri` нельзя механически вставлять в любой config. Версионные фрагменты и установка — [[R3#3. Config v2 и v3 без смешивания plugin IDs|конфигурация containerd]].

## 6. Владение и восстановление

Kubelet управляет Kubernetes workload через CRI. Не удаляют его containers, snapshots или images посредством ctr ради освобождения диска: reconciliation, GC и runtime metadata могут разойтись. Сначала используют штатные политики kubelet и данные CRI. Для standalone workload выбирают соответствующий клиент и отдельное пространство владения.

Метаданные, content и snapshots связаны; произвольное копирование одного каталога работающего daemon не гарантирует согласованный backup. Persistent volumes приложения имеют отдельный жизненный цикл, обычно за пределами image store. Восстановление runtime и восстановление данных приложения проектируют отдельно.
''', '''Чем content blob отличается от snapshot?
Почему container может существовать без task?
Зачем нужен shim между containerd и runc?
Чем k8s.io отличается от Linux namespace?
Почему пустой ctr default не доказывает отсутствие контейнеров?''',
    'Containerd разделяет content, metadata, snapshots и процессы.|Plugins и shims связывают API с механизмами Linux.|Namespace API и владелец workload определяют правильную диагностику.',
    '''Content store::Хранилище адресуемых по digest blobs образов.
Snapshotter::Компонент подготовки и управления файловой системой контейнера.
Task::Исполняющийся объект процесса в native модели containerd.
Lease::Ссылка жизненного цикла, защищающая нужные объекты от GC.''','F8 F5 R2 R3 R4 R5')

    add('R2', r'''
## 1. CRI как контракт kubelet

**Container Runtime Interface (CRI)** — gRPC-интерфейс, через который kubelet управляет контейнерами и Pod sandbox, а также images. CRI определяет запросы и ответы, а не формат Dockerfile или реализацию ядра. Современный Kubernetes требует поддерживаемый CRI v1; legacy v1alpha2 не является заменой. Совместимость версий проверяют для фактического Kubernetes и runtime.

RuntimeService управляет sandbox, containers, status, exec/attach/port-forward и stats. ImageService отвечает за pull/list/status/remove images. Endpoint часто один Unix socket, но разделение сервисов логическое. **OCI** определяет image/runtime спецификации другого уровня: CRI не запускается вместо runc и не заменяет OCI bundle.

## 2. Pod sandbox и общие ресурсы

Pod sandbox создаёт окружение, к которому подключаются контейнеры Pod: прежде всего сеть и связанные namespace настройки. Linux-реализация часто использует небольшой sandbox/pause процесс для удержания namespace. Точный image и runtime handler определяет конфигурация, а не универсальный tag из учебника.

```mermaid
flowchart LR
    K["Kubelet"] --> S["RunPodSandbox"]
    S --> N["Сетевой namespace и CNI"]
    K --> I["PullImage"]
    I --> C["CreateContainer"]
    S --> C
    C --> T["StartContainer"]
    T --> Q["Status, logs, stop, remove"]
```

Ошибка sandbox происходит до нормального старта приложения. Поэтому смена app image не исправит отсутствующий CNI config или недоступный sandbox image. CNI обеспечивает подключение сети в выбранной реализации; CSI/PV storage относится к другим контрактам и контроллерам, CRI получает нужные mounts.

## 3. Жизненный цикл и идентификаторы

Sandbox ID и container ID различаются; Pod UID от Kubernetes — ещё одна идентичность. При restart контейнера Pod может сохранить sandbox, а при пересоздании Pod изменяются все связанные объекты. Диагностика связывает Kubernetes metadata с runtime ID, не выбирая первый похожий процесс.

Image pull может пройти успешно, но create завершиться ошибкой из-за spec, mount, cgroup или security profile. Start может пройти, но процесс сразу упасть. Готовность приложения оценивается kubelet probes и внешним запросом, не одним успешным CRI response.

## 4. Проверка интерфейса через crictl

На Linux-node с установленным совместимым `crictl` и известным containerd socket:

```bash
sudo crictl --runtime-endpoint unix:///run/containerd/containerd.sock \
  --image-endpoint unix:///run/containerd/containerd.sock version
sudo crictl --runtime-endpoint unix:///run/containerd/containerd.sock info
sudo crictl --runtime-endpoint unix:///run/containerd/containerd.sock pods
sudo crictl --runtime-endpoint unix:///run/containerd/containerd.sock ps -a
```

Ожидается runtime information и список CRI-объектов. На пустом standalone host список может быть пуст, NetworkReady может быть false до настройки CNI. Ошибка `unknown service runtime.v1.RuntimeService` обычно требует проверки CRI plugin, endpoint и совместимости API, а не только наличия процесса containerd.

`ctr version` отвечает о native API и не доказывает, что CRI работает. Настройка `/etc/crictl.yaml` и различия клиентов — [[R5|ctr, nerdctl и crictl]].

## 5. Docker и удаление dockershim

Docker Engine API не является CRI. Исторический dockershim в kubelet связывал Kubernetes с Docker; его удаление не отменило OCI images и не требует переписывать Dockerfile. Для Engine существует внешний cri-dockerd с отдельным lifecycle, а containerd/CRI-O предоставляют другой прямой путь. Kubernetes не обязан иметь Docker CLI или daemon на node.

Сборка image с Docker/BuildKit и запуск в containerd совместимы при соблюдении image/platform/spec требований. Различия начинаются в runtime config, сетях, logs и storage lifecycle. Не переносят Docker Compose ports или Docker network driver параметры напрямую в Pod spec.

## 6. Граница ответственности

Kubelet решает, какие контейнеры должны быть на node, и управляет probes/restarts. Runtime выполняет запросы и сообщает состояние. CNI создаёт сетевое подключение, network dataplane реализует маршрутизацию/политику, приложение отвечает за собственный протокол и recovery. Правильная причина сбоя находится на одной из этих границ; [[R8|runtime troubleshooting]] строится именно по ним.
''', '''Чем CRI отличается от OCI?
Почему Sandbox ID и Container ID не взаимозаменяемы?
Доказывает ли ctr version работоспособность CRI?
Почему удаление dockershim не отменяет Docker images?
Кто отвечает за readiness приложения?''',
    'CRI связывает kubelet с runtime services и images.|Sandbox подготавливает среду Pod до запуска приложения.|Диагностика различает API, CNI, OCI runtime и прикладную готовность.',
    '''CRI::Контракт управления runtime со стороны kubelet.
Pod sandbox::Runtime-окружение общих ресурсов Pod.
RuntimeService::CRI-сервис управления sandbox, контейнерами и исполнением.
ImageService::CRI-сервис управления образами.''','F7 F8 R1 R5 R6 R8')

    add('R3', r'''
## 1. Выбор способа установки

containerd поставляется дистрибутивными пакетами, vendor-пакетами и upstream binaries. Их состав различается: runc, CNI plugins, systemd unit и defaults могут не входить в один архив. Для воспроизводимости записывают источник, версии и checksums, а не предполагают, что любой `containerd` означает полный Kubernetes-node.

Сценарий ниже — **новая отдельная Ubuntu 24.04 VM с systemd**, без Docker Engine, Kubernetes и прежних runtime данных. Используется пакет дистрибутива. На действующем Docker-хосте пакет `containerd.io` может управляться Docker; не заменяют его через `apt install containerd` и не удаляют конфликтующие пакеты без миграции.

## 2. Пакет и исходная проверка

```bash
cat /etc/os-release
dpkg-query -W containerd containerd.io runc 2>/dev/null || true
sudo apt-get update
apt-cache policy containerd runc
sudo apt-get install containerd runc
containerd --version
runc --version
sudo systemctl enable --now containerd
sudo systemctl status containerd --no-pager
sudo ctr version
sudo ctr plugins ls
```

Версию выбирают по поддержке/security updates дистрибутива и требованиям целевого Kubernetes. Если доступный пакет не подходит, используют отдельную документированную upstream/vendor установку целиком, не смешивая binaries разных источников наугад. `ctr version` проверяет связь клиента с daemon, plugins — нужные подсистемы. Сам по себе статус active не доказывает CRI NetworkReady.

Далее создают config **в новый файл**: `containerd config default > containerd.generated.toml`. Он описывает defaults установленного binary, а не текущую эффективную конфигурацию daemon. `systemctl cat containerd` показывает реальный ExecStart, imports и путь config. Существующий `/etc/containerd/config.toml` сохраняют и сравнивают; его не перезаписывают вслепую.

## 3. Config v2 и v3 без смешивания plugin IDs

В containerd 1.x обычная схема — config version 2. В 2.x введена version 3 с изменёнными plugin IDs; v2 может конвертироваться, legacy v1 удалена в 2.0. Версия config не равна major version бинарного файла. Ниже **фрагменты для редактирования generated config**, а не замена всех defaults.

Для containerd 1.x / config v2:

```toml
version = 2
[plugins."io.containerd.grpc.v1.cri".containerd]
  snapshotter = "overlayfs"
[plugins."io.containerd.grpc.v1.cri".containerd.runtimes.runc]
  runtime_type = "io.containerd.runc.v2"
[plugins."io.containerd.grpc.v1.cri".containerd.runtimes.runc.options]
  SystemdCgroup = true
```

Для containerd 2.x / config v3:

```toml
version = 3
[plugins.'io.containerd.cri.v1.images']
  snapshotter = "overlayfs"
[plugins.'io.containerd.cri.v1.runtime'.containerd.runtimes.runc]
  runtime_type = "io.containerd.runc.v2"
[plugins.'io.containerd.cri.v1.runtime'.containerd.runtimes.runc.options]
  SystemdCgroup = true
```

Если таблица уже есть, меняют её поля, не добавляют второй такой же TOML header. Проверяют `disabled_plugins`: нужный CRI не должен быть отключён. На systemd/cgroup v2 node systemd driver согласуют с kubelet; автоматическое определение зависит от версии/runtime capabilities и не позволяет игнорировать фактический результат.

## 4. Применение на новой VM

После ручной проверки выбранного generated config его сохраняют под отдельным именем `containerd.reviewed.toml`. До установки проверяют parse с помощью установленного containerd:

```bash
containerd --config "$PWD/containerd.reviewed.toml" config dump > containerd.effective.toml
sudo install -d -m 0755 /etc/containerd
```

На **новой** VM, где нет нужного существующего config, устанавливают `sudo install -m 0644 containerd.reviewed.toml /etc/containerd/config.toml`, затем:

```bash
sudo systemctl restart containerd
sudo systemctl status containerd --no-pager
sudo ctr plugins ls
sudo journalctl -u containerd --since '-5 min' --no-pager
```

Parse не проверяет существование устройств, runtime binaries и доступность всех plugins: journal после restart обязателен. На рабочей node изменения выполняют с maintenance/drain и планом rollback, а не повторяют новый-host сценарий.

## 5. CNI, registry и sandbox image

CNI binaries и network config — отдельные входы. Standalone nerdctl может использовать свои CNI defaults, Kubernetes CNI add-on управляет node networking по собственной инструкции. Нельзя поверх действующего cluster CNI записать случайный bridge config в `/etc/cni/net.d`. Пустой CNI на ещё не включённой в кластер VM объясняет NetworkReady false.

Registry CA/mirrors/credentials настраивают согласно версии через поддерживаемые registry hosts/config_path. CRI config и `ctr --hosts-dir` не следует считать автоматически одним resolver. Sandbox image выбирают совместимый и доступный в конкретной среде; версию не угадывают и не меняют на приложение. Детали — [[R6|Kubernetes integration]] и [[R7|безопасность]].

## 6. Обслуживание

Перед upgrade фиксируют config/imports, plugins, snapshots, runtime handlers и версии kubelet. Сначала staging, затем согласованное обслуживание node. Смена snapshotter/data root не является простой косметической настройкой и может скрыть доступ к прежним объектам. Приложения восстанавливают из их manifests и собственных backups; ручная очистка `/var/lib/containerd` недопустима как универсальная починка.
''', '''Почему нельзя смешивать containerd и containerd.io на действующем хосте?
Чем config default отличается от config dump?
Почему version=3 не вставляют в любой старый пример?
Что не проверяет успешный parse TOML?
Кто должен управлять CNI config Kubernetes-node?''',
    'Установка фиксирует источник пакетов и полный состав runtime.|Config соответствует версии и plugin IDs установленного binary.|CNI, registry и kubelet требуют отдельных согласованных настроек.',
    '''Config schema::Версия структуры и допустимых полей конфигурации.
Plugin ID::Полное имя подсистемы containerd в конфигурации.
Config import::Подключение дополнительного конфигурационного файла.
Data root::Каталог постоянного состояния runtime.''','R1 R2 R6 R7 R8')

    add('R4', r'''
## 1. Три компонента с разными сроками жизни

containerd управляет объектами через API. Runtime v2 shim обслуживает lifecycle и I/O задачи и взаимодействует с OCI runtime. **runc** читает OCI runtime spec, настраивает namespaces/cgroups/mounts/security и создаёт процесс. Имя `io.containerd.runc.v2` относится к shim integration, а не к версии OCI spec или «runc 2».

Кратковременный вызов runc не должен оставаться главным управляющим daemon каждого процесса. Shim позволяет дождаться exit, передать сигналы и связать состояние с containerd. Это облегчает отделение runtime lifecycle от daemon reconnect, но не защищает от потери host kernel или повреждения rootfs.

## 2. OCI bundle

**Bundle** содержит `config.json` и root filesystem, обычно `rootfs/`. Spec описывает argv, environment, user, root, mounts и Linux settings. Image — транспортируемый артефакт с layers/config; bundle — подготовленное окружение исполнения. Containerd превращает image/snapshot и настройки клиента в runtime spec.

```mermaid
flowchart LR
    A["OCI image и настройки workload"] --> B["Snapshot rootfs и config.json"]
    B --> C["runc create/start"]
    C --> D["Процесс в namespaces и cgroups"]
    E["Shim"] --> C
    E --> D
```

Спецификация указывает желаемые параметры, ядро обеспечивает ограничения. Корректный JSON может быть неприменим к конкретной системе: отсутствует capability, cgroup controller или mount source.

## 3. Изолированный пример runc без Docker

Только на отдельной учебной Linux VM с containerd, runc и Python 3 из [[R3|установки]], без production workloads. Используется отдельный namespace `kb-runc` и новый каталог `~/kb-runc-demo`; имена не должны существовать. Пример запускает root внутри отдельного namespace и предназначен для понимания OCI, а не как безопасный шаблон приложения.

```bash
mkdir -p "$HOME/kb-runc-demo/rootfs"
cd "$HOME/kb-runc-demo"
sudo ctr --namespace kb-runc images pull docker.io/library/alpine:3.21
sudo ctr --namespace kb-runc images mount docker.io/library/alpine:3.21 "$PWD/rootfs"
runc spec
python3 - <<'PY'
import json
from pathlib import Path
p = Path('config.json')
spec = json.loads(p.read_text())
spec['process']['terminal'] = False
spec['process']['args'] = ['/bin/sh', '-c', 'printf "hello OCI\\n"; id']
spec['root']['path'] = 'rootfs'
spec['root']['readonly'] = True
p.write_text(json.dumps(spec, indent=2) + '\n')
PY
sudo runc --root /run/kb-runc-demo run kb-oci-demo
```

Ожидаются `hello OCI` и результат id, затем exit 0. Внешняя сеть не настраивается, shell должен находиться в выбранном rootfs. `runc spec` создаёт defaults текущей версии; существующий config не перетирают. При failure сначала изучают сообщение и состояние `sudo runc --root /run/kb-runc-demo list`. `run` обычно завершает lifecycle и удаляет state после выхода; оставшийся остановленный объект удаляют отдельно только после проверки.

После завершения и отсутствия running task выполняют:

```bash
sudo ctr --namespace kb-runc images unmount "$PWD/rootfs"
sudo ctr --namespace kb-runc images remove docker.io/library/alpine:3.21
```

Не удаляют каталог rootfs рекурсивно, пока он mounted. Image удаляется только из собственного учебного namespace; глобальные content files вручную не трогают. Если команда runc завершилась ошибкой, сначала освобождают именно её state/mounts, не используют broad cleanup.

## 4. Create, start, kill, delete

Раздельные OCI операции позволяют создать окружение до запуска процесса. `kill` посылает сигнал, `delete` удаляет runtime state; они не означают автоматическое удаление image или application volume. Для запущенного через containerd workload прямое управление runc обходит владельца и способно рассинхронизировать состояние.

Runtime binary выполняется с существенными правами, поэтому его уязвимости и обновления влияют на host isolation. Права на bundle, config, rootfs и пути state должны исключать подмену недоверенным пользователем между проверкой и запуском. Не используют произвольный rootfs из неизвестного источника.

## 5. Другие runtimes

crun реализует OCI runtime с другой реализацией; gVisor и Kata добавляют иную границу изоляции через соответствующие shims/handlers. RuntimeClass Kubernetes выбирает заранее настроенный handler; установка YAML RuntimeClass не устанавливает binary и не доказывает поддержку devices, сети или storage.

Выбор runtime проверяют на нужных syscalls, performance, cgroups, observability и модели угроз. OCI-совместимость не означает идентичную изоляцию или полную поддержку всех расширений. В production управляют через containerd/CRI, оставляя прямой runc для ограниченной диагностики и изучения механизма.
''', '''Почему shim и runc не являются одним процессом?
Чем OCI bundle отличается от image?
Что означает v2 в io.containerd.runc.v2?
Почему нельзя управлять Kubernetes-процессом напрямую через runc?
Почему RuntimeClass не устанавливает runtime?''',
    'Containerd, shim и OCI runtime выполняют разные обязанности.|Bundle связывает rootfs с исполняемой спецификацией.|Низкоуровневый запуск изучают в изолированной среде, не обходя владельца production workload.',
    '''OCI bundle::Каталог rootfs и runtime config.json для запуска.
Shim::Промежуточный управляющий процесс между containerd и runtime/task.
Runtime handler::Именованная конфигурация исполнения, выбираемая через CRI.
RuntimeClass::Kubernetes-ресурс выбора настроенного runtime handler.''','F7 F8 R1 R3 R6 R7')

    add('R5', r'''
## 1. Выбор клиента по интерфейсу и владельцу

| Клиент | Интерфейс | Основная роль | Ограничение |
|---|---|---|---|
| ctr | Native containerd API | Диагностика и низкоуровневые операции | Не является полноценным CRI-клиентом |
| nerdctl | Native API и дополнительные интеграции | Docker-подобный standalone workflow | Нужны отдельные CNI/BuildKit и другие компоненты по функции |
| crictl | CRI RuntimeService/ImageService | Диагностика Kubernetes runtime | Не управляет Kubernetes desired state |
| docker | Engine API | Workload Docker Engine | Другой API и часто другой instance/socket |

Наличие похожих команд `images`, `run`, `ps` не означает взаимозаменяемость. `ctr --namespace k8s.io` даёт native view CRI-managed metadata, но не превращает ctr в kubelet. Metadata namespace не является Linux netns или Kubernetes namespace.

## 2. Безопасная native диагностика

На Linux host с containerd, без изменения workload:

```bash
sudo ctr version
sudo ctr namespaces list
sudo ctr plugins ls
sudo ctr --namespace k8s.io containers list
sudo ctr --namespace k8s.io tasks list
sudo ctr --namespace k8s.io images list
```

Если Kubernetes здесь отсутствует, пустой список ожидаем. Для другого socket задают `--address` по действительной unit/config. Не подставляют Docker-managed socket наугад. `ctr plugins ls` различает доступность конкретного plugin и доступность daemon в целом.

Для отдельного standalone примера, не в `k8s.io`:

```bash
sudo ctr --namespace kb-native images pull docker.io/library/alpine:3.21
sudo ctr --namespace kb-native run --rm docker.io/library/alpine:3.21 kb-native-test /bin/echo native-ok
sudo ctr --namespace kb-native images remove docker.io/library/alpine:3.21
```

Ожидается `native-ok`. Здесь не требуется внешний networking процесса, CNI и published port. Этот пример не описывает production service manager, restart policy или Compose; для них выбирают подходящий верхний слой.

## 3. Nerdctl и состав установки

nerdctl предоставляет знакомые `run`, `logs`, `build`, Compose-подобные workflows, но Docker Engine не устанавливает. Minimal archive и full distribution различаются; наличие команды build требует доступного BuildKit, а обычная bridge-сеть — CNI plugins/config. Rootless использует дополнительные компоненты и delegation. Версии и поддержка Compose-полей проверяются именно у nerdctl.

После отдельной установки утверждённого nerdctl bundle на standalone host:

```bash
nerdctl --version
sudo nerdctl --namespace kb-standalone info
sudo nerdctl --namespace kb-standalone run --rm --net none \
  docker.io/library/alpine:3.21 echo nerdctl-ok
```

`--net none` намеренно исключает требование подключённой CNI сети для этого процесса, но pull выполняется daemon/client по своему пути и требует registry access. Ожидается `nerdctl-ok`. Переход к обычному bridge требует законченной установки CNI; не пишут nerdctl network defaults поверх CNI Kubernetes-node. Флаг namespace не обеспечивает security isolation от администратора socket.

## 4. Crictl и явный endpoint

crictl устанавливают совместимой с целевым Kubernetes ветки, проверяя официальный release и целостность. На node администратор создаёт `/etc/crictl.yaml` с фактическим socket:

```yaml
runtime-endpoint: unix:///run/containerd/containerd.sock
image-endpoint: unix:///run/containerd/containerd.sock
timeout: 10
debug: false
```

```bash
sudo crictl version
sudo crictl info
sudo crictl pods
sudo crictl ps -a
sudo crictl images
```

Это не создаёт Pod и не применяет Kubernetes manifest. `crictl logs <container-id>`, `inspect <container-id>`, `inspectp <sandbox-id>` читают конкретные объекты после выбора ID из списка. Нельзя путать Pod UID с sandbox ID и container ID. Некоторые CRI команды поддерживают дополнительные flags в зависимости от версии; для automation используют machine-readable output и проверяют help.

## 5. Почему не управляют desired state через debug-клиент

`crictl stop/rm` напрямую меняет runtime, но kubelet может немедленно создать замену. `ctr delete` ещё сильнее обходит CRI bookkeeping. Для deployment/scale/drain используют Kubernetes API, а crictl — для диагностики node, в том числе когда API server недоступен. Исключительные аварийные действия требуют понимания владельца и последующего reconciliation.

Разовая проверка `crictl pull` может отличаться от kubelet pull, поскольку kubelet передаёт imagePullSecrets и credential-provider данные. Успешный ctr pull не доказывает работоспособность CRI resolver, а неуспешный crictl без credentials не доказывает неверный Pod secret.

## 6. Критерий правильной команды

До mutation отвечают: какой daemon/socket, какой metadata namespace, какой владелец и какой ожидаемый lifecycle? Read-only списки безопаснее для первого шага. Если задача относится к приложению Kubernetes, начинают с Pod events/status и переходят к CRI ID. Если к standalone — используют отдельное пространство и сохранённый manifest, не смешивая независимые managers одного контейнера.
''', '''Почему ctr в k8s.io всё ещё не CRI client?
Какие зависимости nerdctl нужны для build и сети?
Почему run --net none не отменяет registry access для pull?
Как imagePullSecrets объясняют различие crictl и kubelet pull?
Почему crictl stop не меняет desired state Kubernetes?''',
    'Клиента выбирают по API, а не похожему названию команды.|Socket, namespace и владелец workload проверяют до mutation.|Crictl помогает runtime-диагностике, Kubernetes API управляет desired state.',
    '''Native API::Собственный интерфейс containerd, отличный от CRI.
CRI endpoint::Адрес сервера RuntimeService/ImageService.
Bookkeeping::Согласованные метаданные владельца о созданных ресурсах.
Credential provider::Механизм предоставления credentials для получения images.''','R1 R2 R3 R6 R8')

    add('R6', r'''
## 1. Что требуется Kubernetes-node

Рабочая node объединяет совместимые kubelet/containerd/CRI версии, согласованный cgroup driver, доступ к registry и sandbox image, CNI networking и host prerequisites. Установка одного containerd не делает node Ready. Версии выбирают по официальной compatibility/support политике выбранной платформы и дистрибутива; не предполагают бесконечную поддержку старой minor.

Для управляемого кластера runtime обычно обслуживает provider; ручная замена binary/config может быть неподдерживаемой. В self-managed среде изменения node сначала испытывают на staging и проводят через maintenance/drain с учётом disruption budget. Этот конспект объясняет интеграцию runtime, а не заменяет полный bootstrap control plane.

## 2. Endpoint и CRI plugin

Kubelet должен обращаться к фактическому Unix socket containerd, часто `unix:///run/containerd/containerd.sock`. Его задаёт bootstrap tool/конфигурация kubelet; путь нельзя угадывать по наличию каталога. Несколько установленных runtimes требуют явного выбора. В containerd нужный CRI plugin не должен быть disabled и должен иметь healthy status.

```bash
sudo systemctl status containerd kubelet --no-pager
sudo ctr plugins ls
sudo crictl --runtime-endpoint unix:///run/containerd/containerd.sock version
sudo crictl --runtime-endpoint unix:///run/containerd/containerd.sock info
sudo systemctl cat kubelet
```

На уже настроенной node ожидается поддерживаемый CRI API и runtime ready. Unit/drop-ins kubelet показывают источники flags, но секреты и kubeconfig не выводят в общий diagnostic report. Системный socket containerd может отличаться от Docker-managed instance.

## 3. Cgroup driver и ресурсы

На systemd host с cgroup v2 предпочтительно согласовать systemd driver runtime и kubelet, соблюдая single-writer управление cgroup деревом. В containerd runc options это `SystemdCgroup = true` по [[R3#3. Config v2 и v3 без смешивания plugin IDs|соответствующей версии config]]. Старые и новые plugin IDs различаются.

В kubelet ручная настройка выглядит как поле `cgroupDriver: systemd` его KubeletConfiguration. Современные версии могут получать driver через CRI RuntimeConfig, но это зависит от Kubernetes feature/version и runtime поддержки. Поэтому сначала проверяют способ управления конкретного bootstrap tool и фактические logs, а не добавляют противоречивые flags в несколько файлов.

Смена driver на действующей node — миграция: уже созданные cgroups и sandbox могут остаться в прежней схеме. Нередко безопаснее подготовить новую node и перенести workload штатно. CPU/memory requests/limits из Kubernetes переводятся по стеку kubelet → CRI → OCI/cgroup; enforcement проверяют на node, а планирование — в scheduler.

## 4. CNI и sandbox

CNI add-on устанавливает binaries/config и формирует сетевой dataplane согласно своей архитектуре. Containerd вызывает нужный сетевой путь при создании sandbox, но сам не заменяет полноценный cluster network. `NetworkPluginNotReady` часто указывает на отсутствие config/binaries или неготовность CNI, а не ошибку приложения.

Не создают случайный standalone bridge config в `/etc/cni/net.d` рядом с cluster add-on: выбор конфигурации может измениться и разрушить Pod networking. Проверяют инструкции своего CNI, его DaemonSet/events и node journal. Host routing, forwarding, firewall и sysctls готовят под этот CNI; blanket flush rules не является допустимой установкой сети.

Sandbox image должен быть доступен node с правильной платформой и trust chain. В закрытой среде заранее зеркалируют все необходимые artifacts и согласуют image reference в version-specific config. Ошибка pull pause image возникает ещё до app container и не исправляется сменой readiness probe.

## 5. Registry и credentials

CRI registry hosts/CA конфигурация принадлежит node runtime; Pod imagePullSecrets предоставляет kubelet для нужного workload. Native ctr pull может использовать другой resolver config. Проверяют DNS/CA/time/proxy, repository path, digest и scopes. Не отключают TLS verification, чтобы скрыть неверный CA bundle.

`ImagePullBackOff` — режим повторов после ошибки, а не первопричина. В Pod events обычно есть исходное сообщение: denied, manifest unknown, timeout или certificate failure. Выбирают исправление по нему и проверяют новый pull через тот же реальный путь.

## 6. Подтверждение интеграции

С административной машины с разрешённым kubeconfig читают `kubectl get nodes -o wide`, `kubectl describe node <node>` и events Pod. На node сопоставляют `crictl pods`, `ps -a`, inspectp/inspect и journal containerd/kubelet. Node Ready не доказывает готовность каждого приложения; внешний запрос и probes дополняют проверку.

Для изменения runtime сначала оценивают impact и capacity остальных nodes, затем штатно drain по принятой процедуре. Не копируют универсальный drain с `--delete-emptydir-data` без понимания потери локальных данных. После maintenance возвращают node в scheduling только после проверки runtime, CNI, storage и реального workload.
''', '''Почему containerd active не означает node Ready?
Как kubelet находит CRI endpoint?
Почему driver cgroups должен быть согласован?
Почему нельзя писать произвольный bridge CNI config на cluster node?
Что отличает ImagePullBackOff от его исходной ошибки?''',
    'Интеграция требует согласованного runtime, kubelet, CNI и registry.|Версии определяют config и способ выбора cgroup driver.|Готовность проверяют на границах node, sandbox, контейнера и приложения.',
    '''Node Ready::Состояние node по условиям Kubernetes, не гарантия готовности всех приложений.
RuntimeConfig::CRI-возможность передачи runtime configuration клиенту.
Drain::Штатное выведение workload с node перед обслуживанием.
ImagePullBackOff::Состояние увеличивающихся пауз между неудачными pull попытками.''','R2 R3 R5 R7 R8')

    add('R7', r'''
## 1. Модель привилегий runtime

Доступ к containerd socket позволяет управлять процессами, rootfs и mounts с полномочиями daemon. Metadata namespace `k8s.io` или `default` не является самостоятельной границей между недоверенными пользователями. Socket не публикуют без защиты, не делают world-writable и не передают обычному приложению.

Rootless containerd — отдельная конфигурация с user namespaces, subordinate IDs, RootlessKit/networking и cgroup delegation. Непривилегированный `USER` внутри контейнера не означает rootless daemon. Общие механизмы — [[F9|rootless и модели безопасности]], а Docker-specific setup не копируют буквально в containerd.

## 2. Ограничения процесса

SecurityContext Kubernetes или standalone OCI spec задаёт UID/GID, capabilities, seccomp, LSM, read-only rootfs и mounts. Runtime применяет их через ядро. `privileged` существенно расширяет доступ и часто снимает важные ограничения; его не используют как автоматический ответ на permission error.

Контейнер с hostPath, host PID/network, devices или runtime socket может пересечь ожидаемые границы. Образ без shell не защищает от уязвимого приложения и опасного mount. Проверяют фактический OCI spec/cgroup и node security policy, а не только намерение автора YAML.

## 3. CPU, память и PIDs

Kubernetes requests влияют на scheduling и веса/резервирование согласно политике; limits задают runtime enforcement в поддерживаемой модели. Memory limit — общий бюджет, включающий не только managed heap. CPU quota может вызывать throttling и latency; PIDs/controller ограничивает tasks. Теория cgroup — [[F4|управление ресурсами]].

`crictl stats` показывает runtime measurements, но долгосрочная оценка требует monitoring. OOM подтверждают state, kubelet/events и kernel journal; exit 137 не доказывает причину. Обновление quota в metadata без изменения декларативного source не является устойчивой настройкой.

На systemd/cgroup v2 управление деревом согласуют через systemd driver. В rootless лимиты требуют реального delegation нужных controllers. Отсутствие host root не гарантирует автоматического наличия CPU/memory enforcement.

## 4. Registry trust и supply chain

TLS trust проверяет transport к registry, digest фиксирует содержимое, подпись/attestation и policy подтверждают ожидаемое происхождение по принятой модели. Эти свойства различаются. Зеркало registry становится частью цепочки доверия: право resolve тега позволяет влиять на выбранное содержимое, а не только отдавать blob.

Независимый `hosts.toml` пример для **условного внутреннего registry** `registry.example.internal`, при реально установленном CA по указанному path:

```toml
server = "https://registry.example.internal"
[host."https://registry.example.internal"]
  capabilities = ["pull", "resolve"]
  ca = "/etc/containerd/certs.d/registry.example.internal/ca.crt"
```

Файл располагают в соответствующем registry host directory; CRI `config_path` включают в правильной images/CRI секции версии containerd. Имя `.internal` здесь только пример и не описывает сеть пользователя. Разрешённая CA должна соответствовать реальному имени/chain, время хоста корректно. Credentials через workload mechanisms не записывают в Git или открытый hosts file. `skip_verify` не является правильной заменой настройке CA.

## 5. Диск, garbage collection и данные

Content, snapshots, logs и application volumes расходуют разные области. GC runtime удаляет недостижимое content, kubelet имеет свои image/container GC policies, а persistent data управляется storage-слоем приложения. Ручной `rm` в `/var/lib/containerd` нарушает references и способен вывести node из строя.

Leases и активные snapshots объясняют, почему удаление tag не освобождает всё немедленно. Проверяют df/inode, image usage, snapshots и retention. При дефиците диска освобождают только подтверждённо ненужные ресурсы штатным владельцем; единственный rollback image или backup нельзя считать мусором по возрасту.

## 6. Обновления и изоляция

Обновляют containerd, runc, kernel и CNI по согласованной политике, проверяя совместимость на staging. Для недоверенных workloads рассматривают отдельные VM/nodes или sandbox runtimes с подходящей моделью угроз. RuntimeClass выбирает заранее установленный handler и требует тестов сети/storage/syscalls, см. [[R4#5. Другие runtimes|другие runtimes]].

Аудит фиксирует субъект доступа, выбранный artifact, конфигурацию ограничений и изменения node. Диагностические specs могут содержать env/secrets, поэтому перед экспортом их очищают. Доступ администратора к host остаётся сильнее контейнерной изоляции: этот уровень доверия учитывают отдельно.
''', '''Почему namespace containerd не даёт multi-tenant security?
Какие свойства различают TLS, digest и подпись image?
Что требует enforcement ресурсов в rootless?
Почему GC и backup приложения относятся к разным данным?
Почему skip_verify не исправляет доверие к CA?''',
    'Права socket и host определяют верхнюю границу доверия.|Изоляция процесса и resource limits проверяются фактически.|Supply chain, GC и обновления имеют отдельные согласованные политики.',
    '''Enforcement::Фактическое применение ограничения механизмом runtime/ядра.
Attestation::Проверяемое утверждение о свойствах или происхождении артефакта.
Resolve capability::Право registry endpoint разрешать tag в digest.
Garbage collection::Удаление недостижимых объектов по графу ссылок.''','F4 F9 R1 R3 R4 R6')

    add('R8', r'''
## 1. От симптома к этапу lifecycle

Определяют node, Pod UID, sandbox/container ID и время ошибки. Разделяют связь с daemon, CRI API, image pull, sandbox/CNI, OCI create/start и завершение приложения. Сообщение `ContainerCreating` — состояние Kubernetes, внутри которого могут скрываться разные этапы. Перезапуск containerd до сбора journal не объясняет причину и затрагивает несколько workloads.

```mermaid
flowchart LR
    A["Endpoint и CRI"] --> B["Image pull/unpack"]
    B --> C["Sandbox и CNI"]
    C --> D["OCI create/start"]
    D --> E["Приложение и probes"]
```

Ищут первый неуспешный переход, подтверждая предыдущие. Успех позднего шага в другом Pod не доказывает исправность конкретного runtime handler или image платформы.

## 2. Read-only baseline node

На Linux-node с разрешённым административным доступом и настроенным [[R5#4. Crictl и явный endpoint|crictl endpoint]]:

```bash
containerd --version
runc --version
sudo systemctl status containerd kubelet --no-pager
sudo ctr version
sudo ctr plugins ls
sudo crictl version
sudo crictl info
sudo crictl pods
sudo crictl ps -a
sudo journalctl -u containerd -u kubelet --since '-15 min' --no-pager
df -h
df -i
```

Сравнивают socket/unit/config, plugin status, RuntimeReady/NetworkReady и фактическую ошибку. На standalone host kubelet может отсутствовать — это не само по себе сбой containerd. Вывод содержит внутреннюю топологию и иногда конфигурацию, поэтому публикуют только очищенные фрагменты.

## 3. Диагностическая матрица

| Симптом | Вероятный уровень | Что проверить |
|---|---|---|
| Socket unavailable/refused | Daemon/path/permissions | Unit, endpoint, journal |
| Unknown CRI v1 service | CRI plugin/API | Disabled plugins, version, правильный socket |
| ImagePullBackOff | Registry/image | Исходную ошибку, CA/DNS/auth/platform |
| FailedCreatePodSandBox | Sandbox/CNI | Sandbox image, CNI config/binaries, IPAM |
| OCI runtime create failed | Spec/kernel/runtime | Mount path, cgroups, seccomp/LSM, executable |
| Exec format error | Платформа/файл | Архитектуру manifest, shebang, executable |
| OOMKilled/restarts | Ресурсы/приложение | Limit, usage, kernel и app logs |
| No space left | Storage | Bytes, inode, snapshotter и log paths |

Не все skipped plugins являются ошибкой: filesystem-specific snapshotter может быть не нужен. При failure нужного plugin ищут точное сообщение init, а не требуют активировать все подсистемы.

## 4. Связь Kubernetes с runtime

С административной машины читают `kubectl describe pod <pod> -n <namespace>` и events. На node выбирают соответствующий sandbox по `crictl pods`, затем контейнер по `crictl ps -a` и inspect/inspectp. `crictl logs <container-id>` читает logs конкретной попытки, если они ещё доступны. Упавший предыдущий экземпляр может иметь другой ID.

При working ctr pull и failing kubelet pull сравнивают resolver config и credentials, а не объявляют registry исправным. При sandbox error проверяют CNI и pause image до app logs. При OCI create error приложение могло вообще не стартовать, поэтому отсутствие stdout ожидаемо.

## 5. Storage, cgroups и сеть

Для storage различают content download и unpack/snapshot. Проверяют поддержку OverlayFS backing filesystem, mount permissions, свободные inode и linked references. Не стирают snapshots вручную и не удаляют runtime database. Для cgroups сверяют driver kubelet/runtime и доступные controllers; новый config с неверным plugin ID может формально быть TOML, но не настроить нужный путь.

Для CNI проверяют точный используемый config, plugin binaries, IPAM allocation и node network. Старые allocation files нельзя массово удалять без процедуры выбранного CNI: можно выдать дублирующиеся адреса живым Pods. Не смешивают Docker bridge recipes с Kubernetes dataplane.

## 6. Исправление и проверка восстановления

Выбирают минимальное изменение с понятным impact. Node-level restart/config upgrade выполняют через согласованное maintenance; workload-level fix применяют через Kubernetes desired state. Аварийные прямые stop/delete оставляют исключением с понятным владельцем и последующим resync.

После исправления проверяют CRI readiness, создание sandbox, запуск нового контейнера, probes и реальный пользовательский запрос. Сохраняют причину, version/config diff и результат. Перезапуск, после которого симптом исчез, — восстановление обслуживания; подтверждённая первопричина требует отдельного доказательства и постоянного исправления.
''', '''Как найти первый неуспешный этап lifecycle?
Почему skipped snapshotter не всегда ошибка?
Как связать Pod UID с sandbox и container ID?
Почему отсутствие stdout нормально при OCI create failure?
Почему нельзя массово стирать CNI IPAM allocations?''',
    'Runtime troubleshooting следует этапам создания workload.|CRI, native API и Kubernetes events дают разные части картины.|Исправление проверяют новым lifecycle и пользовательским запросом.',
    '''RuntimeReady::Состояние готовности runtime по CRI.
NetworkReady::Состояние готовности сетевого пути runtime по CRI.
Unpack::Подготовка скачанных image layers для snapshotter.
IPAM allocation::Запись о выделенном сетевому endpoint адресе.''','R1 R2 R3 R5 R6 R7 D13')
