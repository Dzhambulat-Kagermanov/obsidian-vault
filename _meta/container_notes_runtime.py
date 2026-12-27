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
