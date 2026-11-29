# 成员2与成员5导入追加（2026-11-29）

Java17、Maven3.9.11在可选-Pteam-handoff reactor执行clean verify，10个reactor项目均成功。实际JUnit共68项：64通过、4跳过、失败0/错误0；其中原36项全部通过，成员2为23通过/3外部环境未配置跳过，成员5为5通过/1原@Disabled外部测试跳过。原Java与POM源码未修改，原ZIP校验55+76项全部通过。命令、环境、原始/本次证据区别及后续HTTP冒烟结果见[交接验收](evidence/member-handoffs-20261129/acceptance.md)。

2026-11-29收尾：integration真实CI 46228370703成功，但PR检查列表为空，main必需状态门禁拒绝合并。保留失败/拒绝证据，最终仅暂缓GitHub强制状态关联，PR/禁强推/禁删保留；原Java测试未修改，继续实际运行并审查CI，不使用管理员绕过或人工成功状态。详见pr-ci-association-issue-20261129.json。

2026-11-29补充：个人提交84743b0云端运行46228066049通过，事件为workflow_dispatch。多次push/PR未观察到自动运行，配置/Actions启用状态已检查，原因未定；不得将手动结果标为自动。见round4-delivery末节及github-publication-observation-20261129.json。

# 第四阶段远程验收追加（2026-11-29）

Public仓库与三分支/标签已推送。GitHub真实Actions运行46227410922（workflow_dispatch、ubuntu-24.04/Temurin17），实际下载Surefire报告36项，失败/错误/跳过0；匿名GitHub URL全新Clone、标准backend Maven构建36项通过，新随机.env/全新数据卷八服务全healthy、API/Nacos消费者/唯一Leader烟测PASS。远程Clone复用昨日从空缓存下载的依赖，云端首次运行独立下载，不依赖私有.env或个人缓存。新证据evidence/round4/github-*及main-protection-response-20261129.json，详细命令和范围见round4-delivery.md末节。原11月28日“待授权”记录作为历史检查点保留；本轮未删除原记录或测试。最初push未出现自动运行，首次通过的是手动事件，后续事件另记。

# 第四阶段追加（2026-11-28）

原工程与backend布局分别执行Java17 Maven clean verify：实际均36项，失败/错误/跳过均0。未删除原测试。Windows新建独立Compose项目、真实MySQL/Nacos/Sentinel/ZooKeeper；第三轮场次取消/HTTP Mock退款幂等/Leader补偿、双实例共享库读写与故障恢复、Dashboard调规则/重启恢复、Sentinel熔断和ZooKeeper退出/kill/断连恢复均PASS。宿主Java＋容器消费者通过真实Nacos调用得到HTTP200及local-ide-demo响应头。原194项文件哈希未变，原库保留。命令、范围和逐项证据见[round4-delivery.md](round4-delivery.md)及evidence/round4/。

本地H2/Curator JUnit、真实中间件验收与HTTP Mock订单严格分列；正式小组模块尚未接入。GitHub授权/推送/Actions/远程Clone结果待实际执行后追加，不能以此处本机PASS替代。后续记录保留此前真实历史。



# 实际测试记录

## 阶段 1：环境与骨架（2026-11-24）

- 目的：确认 Java、Maven、Docker 可用性与项目结构。
- 环境：Windows PowerShell 7.6.9；项目路径 `<PROJECT_ROOT>`。
- 命令：`java -version`、`mvn -version`、`docker --version`、`docker compose version`。
- 预期：显示工具版本。
- 实际：四个命令最初均未在 PATH 找到。随后在工作区 `_local_tools/` 下载 Temurin JDK 17.0.20.1+1 与 Maven 3.9.11，并分别核对官方 SHA-256、SHA-512。`java -version` 和 `javac -version` 均输出 17.0.20.1。Docker 尚未安装，WSL 提示未安装。
- 命令：`mvn -B -ntp test`（使用本地 JDK/Maven 与本地 Maven 仓库）。
- 实际：2026-11-24 14:44，三个模块均编译成功，`BUILD SUCCESS`；该阶段没有 JUnit 用例，Maven 明确报告 `No tests to run`。
- 命令：`mvn -pl cinema-schedule-service spring-boot:run` 后请求 `GET http://localhost:8081/actuator/health`。
- 预期：服务启动且返回 HTTP 200，`status=UP`。
- 实际：2026-11-24 14:47 服务启动，健康请求返回 HTTP 200 和 `{"status":"UP","groups":["liveness","readiness"]}`；随后手动停止服务。
- 日志位置：本次终端会话；尚未保存截图。

## 阶段 2：排期业务（2026-11-24）

- 目的：验证电影新增/查询/修改/下架、场次创建/查询、同影厅冲突、不同影厅同时间允许、修改冲突、并发创建冲突、REST JSON 响应。
- 环境：Temurin JDK 17.0.20.1+1、Maven 3.9.11、Spring Boot 3.2.9、H2 2.x（MySQL 兼容模式）；MySQL 8 尚未实际运行。
- 命令：项目根目录 `mvn clean test`，最终复测 `mvn test`。
- 预期：五项 JUnit 用例通过。
- 实际：首次失败于 H2 返回多个自动生成列，已指定只取 `id`；REST 测试曾因编译器缺少 `-parameters` 失败，已修复。最终 15:04 的 `mvn test`：5 tests，0 failures，0 errors，`BUILD SUCCESS`。
- 日志位置：`cinema-schedule-service/target/surefire-reports/`。MySQL 实库与服务多实例并发验证待 Docker 可用后执行。
- 2026-11-26 追加验证：为 H2 演示库补齐影厅名称唯一约束及电影、影院、影厅外键；新增影厅维护/物理座位布局、相邻场次边界/下架电影禁止排期两项 JUnit 用例。预期 13 项测试全部通过；执行 `mvn clean package` 后排期模块 11 项、协调模块 2 项均通过，0 failures、0 errors，三个可执行 JAR 构建成功。H2 的结果不代替 MySQL 8 实库验证。

## 阶段 3：Nacos（2026-11-24）

- 目的：验证注册、发现、跨服务调用、两个实例、停止一个实例后的健康路由。
- 环境：Nacos 2.4.3 官方独立发行包（内嵌存储）、排期服务 H2 `demo` 配置，消费者使用 Nacos Discovery 与 LoadBalancer；均在同一 Windows 主机的独立 JVM 中运行。
- 命令：Nacos `startup.cmd -m standalone`；两次启动 `mvn -pl cinema-schedule-service -Dspring-boot.run.profiles=demo spring-boot:run`，第二次设置 `SCHEDULE_PORT=8084`、`SENTINEL_CLIENT_PORT=8720`；启动消费者 `mvn -pl cinema-consumer-demo spring-boot:run`；请求 `/demo/instances` 与 `/demo/showtimes`。
- 预期：发现 8081、8084 两实例；跨服务调用成功；停止 8081 后发现 8084 并仍能调用。
- 实际：15:19 两个实例分别完成 Nacos 注册；15:20 消费者发现两个实例（端口 8081、8084），场次查询返回空 JSON 数组。停止 8081 后 Nacos 实例列表只剩 8084。消费者低于 5 QPS 连续调用 10 次，10 成功、0 限流、0 其他错误。
- 曾出现的问题：停实例后立即快速调用时 10 次中 5 次收到 Sentinel 429；查消费者日志确认是 5 QPS 规则生效，并非旧实例命中。演示消费者的 LoadBalancer 缓存已禁用，便于观察实例摘除。
- 日志位置：本次终端会话的 Nacos/排期服务/消费者日志；未保存截图。Docker 版 Nacos 尚未实测。

## 阶段 4：Sentinel（2026-11-24）

- 目的：验证正常请求、超限 HTTP 429、规则调整后的变化，记录数量与延迟。
- 环境：排期实例端口 8084，Sentinel 客户端 1.8.8；脚本 `scripts/measure_sentinel.py`。以下 A-C 测量时未启动 Dashboard。
- 命令 A：`python scripts/measure_sentinel.py --count 4 --workers 1 --delay-ms 250`，规则 5 QPS。
- 实际 A：4 请求，4 成功，0 限流，平均 71.53 ms，最大 271.04 ms。
- 命令 B：`python scripts/measure_sentinel.py --count 20 --workers 20`，规则 5 QPS。
- 实际 B：20 请求，5 成功，15 限流，0 其他错误，平均 579.44 ms，最大 678.08 ms。
- 命令 C：设置 `SHOWTIME_QUERY_QPS=30` 并重启同一实例，再运行命令 B。
- 实际 C：20 请求，20 成功，0 限流，0 其他错误，平均 652.24 ms，最大 834.99 ms。
- JUnit：`SentinelRules` 调整为拒绝/放行后验证 HTTP 429/200；日志位于 `cinema-schedule-service/target/surefire-reports/`。
- Dashboard 追加实测：本机启动 Sentinel Dashboard 1.8.8（8858）及排期服务 `demo` 配置（8081），请求场次查询后调用 Dashboard 的登录和 `/app/briefinfos.json` 接口。预期能看到健康的 `cinema-schedule-service` 实例；实际返回 `login.success=true`，实例 `192.0.2.8:8720`、`healthy=true`。同机运行时 Dashboard 自身占用 8719，排期客户端自动选择 8720；第二次启动 Dashboard 时为其设置 `-Dcsp.sentinel.api.port=8730`，排期实例继续使用 8720。首次健康检查曾有一次心跳告警，之后再次检查未再告警，Dashboard 已收到实例心跳。日志见 `docs/evidence/sentinel-dashboard-clean-live.log` 和 `docs/evidence/schedule-sentinel-live.log`。
- Dashboard 页面追加实测（2026-11-26）：本机再次启动 Dashboard 与 H2 `demo` 排期服务，登录控制台后打开 `cinema-schedule-service` 的“流控规则”页面。预期显示实例和两条规则；实际页面显示健康实例 `192.0.2.8:8719`，`showtimes-query` 为单机 5 QPS、`ticket-entry` 为单机 10 QPS。截图见 `docs/evidence/REDACTION.md`，应用日志见 `docs/evidence/sentinel-dashboard-ui-live.log` 和 `docs/evidence/schedule-dashboard-ui-live.log`。这证明本机 Dashboard 可查看客户端规则；容器版仍待 Compose 运行后验证。

## 阶段 5：ZooKeeper（2026-11-24）

- 目的：验证双节点选主、Leader 退出、Follower 接管、单主扫描和 dry-run。
- 环境：Curator 5.7.1 TestingServer 内嵌 ZooKeeper；两个 `LeaderCoordinator` 实例参与同一选举路径。
- 命令：`mvn test`。
- 预期：初始恰好一个 Leader；关闭 Leader 后 Follower 接管；每轮只有 Leader 发起对账；dry-run 不调用订单服务。
- 实际：两个 JUnit 用例通过。测试日志显示 `test-A`/`test-B` 的 Leader/Follower 角色切换与两次单主扫描，dry-run 请求 `reconcile-demo-001` 输出 0/0/0。
- 日志位置：`cinema-coordinator/target/surefire-reports/`。
- 独立双进程追加实测：Apache ZooKeeper 3.9.3 官方发行包通过 SHA-512 校验后在本机启动；两个独立 `java -jar` 进程设置 `COORDINATOR_INSTANCE_ID=A/B`、端口 8083/8084、扫描间隔 3000 ms。初始 `A=LEADER、B=FOLLOWER`，只有 A 记录 dry-run 扫描；停止 A 后 B 变为 `LEADER` 并继续记录扫描；恢复 A 后 `A=FOLLOWER、B=LEADER`。三个阶段的完整应用日志在 `docs/evidence/coordinator-a-live.log`、`coordinator-b-live.log`、`coordinator-a-return-live.log`。这次是本机独立进程验证，容器版仍待运行。

## 阶段 6-7：交付与空环境复现

- 已执行：2026-11-26 再次运行 `mvn clean package`，三个 Spring Boot 可执行 JAR 构建成功；Compose YAML 经 PyYAML 解析，包含 8 个服务；`/v3/api-docs` 的 JUnit 请求通过。最新构建共 13 项用例通过（排期 11、协调 2），0 failures，0 errors，`BUILD SUCCESS`。Sentinel Dashboard 已实测实例心跳与健康状态。
- 2026-11-26 时仍未执行：`docker compose config/up`、MySQL 8 实库测试、容器化双协调器选主、从空环境按 README 全链路启动。当日执行 `Get-Command docker` 仍未找到 Docker CLI；2026-11-27 完成情况见下方记录。
- 实库验收脚本预演（2026-11-26）：启动 `demo` 配置的 H2 排期服务后执行 `python scripts/check_mysql.py`。预期脚本能够跑通电影创建/查询、同厅两请求并发冲突、相邻场次、跨厅场次和下架限制；实际返回 `PASS`，并发创建的 HTTP 状态为 `[201,409]`，共创建 3 条场次。应用日志在 `docs/evidence/check-mysql-script-h2-live.log`。本次数据库是 H2，**不是** MySQL 8 实测；脚本将在 Docker 环境启动后对 MySQL 重新执行。
- Docker 首次复现尝试（2026-11-27）：Docker Desktop 4.100.1、Engine/CLI 29.9.3（Linux/amd64）、Compose v5.7.1 已可用。项目本地创建被 `.gitignore` 排除的 `.env`，使用随机演示密码；`docker compose config --quiet` 通过，启动前 `docker ps` 无容器。首次 `docker compose up -d mysql nacos zookeeper` 因旧进程 PATH 找不到已安装的 `docker-credential-desktop` 失败；临时补入 Docker 安装目录后开始拉取。Docker 官方 `hello-world` 小镜像拉取成功，但大镜像连续三次在 `production.cloudfront.docker.com` 发生 TLS 握手或响应头超时。随后通过官方 `crane` 客户端和宿主机代理逐个下载固定版本镜像，使用 `docker load` 导入；没有更改项目所用镜像版本。
- MySQL 8.4 实库验证（2026-11-27）：从 MySQL 官方站下载 Windows ZIP 8.4.13.1 并核对官方 MD5 `d05e97a33b1bb0f49d88f09447bc3f9c`，将本机原生 `mysqld` 仅绑定 `127.0.0.1:3307`；按 `database/init.sql` 初始化，排期服务使用 MySQL Connector/J 连接该库。运行 `python scripts/check_mysql.py` 返回 `PASS`：同一影厅并发创建两场次的 HTTP 状态为 `[201,409]`，相邻时间边界、不同影厅同时排期、电影下架限制均通过，共创建 3 条场次。数据库查询 `SELECT VERSION()` 返回 `8.4.13`，场次表记录数为 3。服务日志 `docs/evidence/schedule-mysql-live.log`，数据库日志 `docs/evidence/mysql-8.4-local-live.log`。这是 MySQL 真实数据库验证；Docker Compose 全链路仍需单独执行。
- Compose MySQL 单服务验证（2026-11-27）：把官方 `mysql:8.4.13` 镜像通过宿主机代理下载并加载到 Docker；执行 `docker compose up -d mysql` 后容器达到 `healthy`，`database/init.sql` 自动建成 `cinema`、`hall`、`movie`、`showtime` 四表。排期 JAR 临时以 `DB_URL=jdbc:mysql://127.0.0.1:3306/cinema_schedule` 连接该容器，`/actuator/health` 返回 `UP`；再次执行 `python scripts/check_mysql.py` 返回 `PASS`，同厅并发状态 `[201,409]`，创建 3 条场次。日志见 `docs/evidence/schedule-docker-mysql-live.log`。已停止临时 JAR，后续仍需验证 Compose 中的应用及其他服务。
- Compose 全链路验证（2026-11-27）：空镜像缓存下导入固定版本 MySQL、Nacos、ZooKeeper、Eclipse Temurin JRE；`docker compose --profile apps build schedule consumer coordinator-a coordinator-b` 以及 `docker compose build sentinel-dashboard` 均成功。启动八个服务后，MySQL 为 `healthy`，排期、消费者健康接口均为 `UP`，Nacos readiness 和 Dashboard 首页均为 HTTP 200。消费者 `/demo/instances` 通过 Nacos 发现容器地址 `192.0.2.1:8081`，`/demo/showtimes` 返回 3 条既有场次。容器化排期服务再次运行 `python scripts/check_mysql.py` 返回 `PASS`，同厅并发为 `[201,409]`，新建 3 条场次。Dashboard 的 `/app/briefinfos.json` 返回 `cinema-schedule-service` 实例 `healthy=true`；`/v1/flow/rules` 返回 `showtimes-query=5 QPS` 和 `ticket-entry=10 QPS`。应用日志 `docs/evidence/app-compose-live.log`，最终健康快照 `docs/evidence/compose-final-health.json`。
- Compose ZooKeeper 双实例选主（2026-11-27）：启动协调器 A/B 后接口显示 `A=FOLLOWER、B=LEADER`，仅 B 执行 dry-run；停止 B，6 秒后 A 成为 Leader，下一轮扫描产生 `lastSuccessfulRequestId=reconcile-59858758`；恢复 B 后 `A=LEADER、B=FOLLOWER`，仍仅一个 Leader。完整容器日志见 `docs/evidence/coordinator-compose-live.log`。因此容器化选主、接管、恢复和 dry-run 均已实测。
- Compose 冷启动复测（2026-11-27）：恢复 Docker Desktop 原始 daemon 配置并重启后，发现 `nacos` 仅满足 `service_started` 时排期与消费者提前启动，注册报 `Client not connected, current status:STARTING` 并退出。已给 Nacos 增加 readiness 健康检查，两个应用改为等待 `service_healthy`。执行 `docker compose --profile apps config --quiet`、`docker compose --profile apps down`（保留数据卷）、`docker compose --profile apps up -d --no-build`，八个服务全部运行；MySQL/Nacos 都为 `healthy`，排期/消费者健康接口为 `UP`，消费者发现 8081 端口，协调器恰有一个 Leader。此轮验证确认停止后可按 README 分阶段重新启动。Docker Hub CDN 超时时，首次导入镜像需通过宿主机代理及 `crane` 补救。最终快照见 `docs/evidence/compose-final-health.json`，启动日志见 `docs/evidence/compose-cold-start.log`。

## 全项目复查（2026-11-27）

- 范围：逐项阅读三个模块源码、控制器、事务 SQL、订单边界、配置、Compose、现有测试和文档；重新执行构建及实库/中间件运行检查。补充 `docs/项目详细说明.md` 并修正架构文档中仍称 MySQL 待验证的过期描述。
- 发现并修复：H2 初始化 SQL 未指定字符编码，Windows 默认编码导致中文种子名称异常；测试和 demo 配置均加入 `encoding: UTF-8`。真实 MySQL 初始化客户端同样曾把中文名称导成乱码，`database/init.sql` 首行加入 `SET NAMES utf8mb4`；重新应用种子数据修正演示影院、影厅名称，保留已有电影和场次。修复后 API 返回“演示影院”“1号厅”“2号厅”。
- 接口修复：参数类型错误统一 400；影厅重复名称和数据库完整性约束冲突统一 409。消费者增加连接 3 秒、读取 5 秒超时，上游 429 映射为统一 429，网络/无实例/其他上游故障映射为 503。新增对应 HTTP 测试。
- 构建：本机 JDK 17、Maven 3.9.11，以本地依赖缓存执行 `mvn -o -B -ntp -Dmaven.repo.local=<WORKSPACE>\_local_tools\m2 clean verify`；排期 12 项、消费者 1 项、协调器 2 项，共 15 项通过，0 失败、0 错误，三个 JAR 构建成功。日志 `docs/evidence/recheck-maven.log`。初次复查测试揭示 H2 编码错误，修复后完整重跑通过。
- 并发测试加强：原来两个请求使用同一电影，电影行锁也能串行化，无法单独证明影厅行锁。本次改为不同电影并发争用同一影厅时段；JUnit 通过。实库脚本每次创建两个独立影厅和两个电影，解决旧脚本反复运行与历史场次相撞的问题。连续运行两次均 `PASS`，均为 `[201,409]`、各提交 3 条场次；记录 `recheck-mysql-run1.json`、`recheck-mysql-run2.json`。
- 容器：重新构建并启动排期和消费者镜像，日志 `recheck-compose-build.log`。实际 API 非数字电影 ID 返回 400、重复影厅名称返回 409；Nacos 发现排期容器；Dashboard 实例健康，规则为 5/10 QPS。记录 `recheck-api-dashboard.json`。
- Sentinel 复测：4 次顺序请求、间隔 300 ms，成功 4、限流 0、其他 0，平均 2051.05 ms；20 次并发请求，成功 5、限流 15、其他 0，平均 2079.54 ms。耗时为本机脚本测得的端到端时间，包含网络访问开销，不作为服务吞吐量基准。记录 `recheck-sentinel-low.json`、`recheck-sentinel-high.json`。
- 协调器复测：停止当时 Leader A，B 接管且产生成功 dry-run 请求 ID；恢复 A 后 A 为 Follower、B 为 Leader。记录 `recheck-election.json`。停止排期服务后消费者实际返回统一 503，随后已恢复排期服务；记录 `recheck-consumer-unavailable.json`。
- 所有本节证据文件均位于 `docs/evidence/`。功能边界：未实现真实订单修复、正式认证、Sentinel 熔断规则、全局集群限流和大规模容量测试；持久层实际为 JdbcTemplate，未使用任务书建议的 MyBatis。详细解释见新增项目说明。
- 最终状态：八个容器全部运行，MySQL/Nacos 健康，排期/消费者为 `UP`，两个协调器恰有一个 Leader；Swagger HTTP 200，OpenAPI 有 16 个路径，消费者发现调用返回 12 条场次。快照 `recheck-final-health.json`，应用日志 `recheck-final-app.log`；文本检查未发现 `.env` 密码被写入项目文档或日志。

## 第二轮完善验收（2026-11-28）

本节新增记录，以上历史记录不覆盖。完整修改文件、实际命令、结果、失败修复过程与证据对照见 [第二轮交付说明](round2-delivery.md)；新增证据单独放 `docs/evidence/round2/`。

- 自动化：保持原15项断言和测试，增加参数/数据库边界、公众/管理员可见性、正式修改订单边界与关闭管理入口、真实Sentinel熔断恢复、实际HTTP Mock幂等、领导权丢失停止重试、ZooKeeper断连恢复、Spring readiness上下文。最终 `mvn -o -B -ntp -Dmaven.repo.local=<WORKSPACE>\_local_tools\m2 clean verify`，排期15、消费者2、协调器6，共23项通过，0失败/0错误，三个JAR生成；证据 `clean-verify-delivery.log`。旧测试只将固定日期换为未来相对日期，避免新建未来时间规则导致过期，不删除失败用例。
- 数据库：MySQL8.4.13既有数据卷上执行新增CHECK迁移，不删数据；实际越界UPDATE被3819拒绝。HTTP金额精度等非法输入400；跨电影同厅并发得到201/409。证据 `mysql-constraints.log`、`mysql-invalid-check.log`、`mysql-concurrency-rerun.json`、`business-132132.json`。seat迁移草案不执行。
- Nacos：两个排期JVM容器共享真实MySQL，同服务名注册；A写B读、B改A读一致；停止B后调用仅A，恢复后12次调用A/B各6次。证据 `nacos-131828.json`，不能解释成H2独立内存库测试。
- Sentinel：默认8081负载脚本4次低速全部200，20次并发5个200/15个429，P95分别28.31/146.09ms；各状态和网络错误分别计数。DegradeRule实验连续异常后阻断、窗口后探测恢复，证据 `circuit-131832.json`。Dashboard阈值5→0后四次全429，重启后实际客户端规则恢复5，证据 `dashboard-132421.json`。普通503和熔断503分开验证，未宣称全局集群限流。
- ZooKeeper/HTTP Mock：四类模拟订单真实计算4/3/1，重复requestId返回原结果且总修复效果始终3；正常stop和强制kill均由其他实例接管。停止ZK并观察连接丢失后，7秒调用数28→28，readiness503；恢复后重新选主和扫描。证据 `mock-132332.json`、`runtime-acceptance.log`。真实订单必须持久幂等、事务和条件更新；正在发送中的请求不能靠LeaderLatch撤销。
- 失败记录保留：`full-maven-1.log`（异常数阈值语义）、`mock-132214.json`（重启期间HTTP重置轮询）、`dashboard-132325.json`（懒启动规则端口等待）；相应修复与重测通过见后续文件。空的首次MySQL输出不能当通过证据，使用rerun文件。初次readiness成员名称问题增加上下文测试解决。
- 健康状态：可选10服务均healthy，快照 `optional-ten-health.json`。验收后恢复原八服务，全部healthy、一个Leader、协调器恢复dry-run、实验端点404禁用；快照 `final-baseline-health.json`、日志 `final-dry-run.log`，`.env`及数据卷保留。
- 交付检查：最终UTF-8清单 `source-manifest-final.json`，检查 `.env`/target/工具排除且保留 `.env.example`/实际证据，`delivery-audit.json` 为PASS；未创建压缩包。新增源码、文档、日志中未检出本地真实密码/token。
- 待小组确认：seat稳定ID与场次座位快照、下架后售票/退款、已售场次修改及订单创建竞态、Nacos订单服务名、正式Security和服务间认证。见 `round2-decisions.md`，没有擅自实施正式协议。

## 第三轮业务闭环与集成准备（2026-11-28）

本节新增，第二轮及更早证据均保留。当前规范见 [业务规则](business-rules.md)、[集成契约](integration-contract.md)、[数据库设计](database-design.md)、[迁移说明](database-migration.md)、[交付说明](round3-delivery.md)。

- 备份与迁移：私有mysqldump在项目外，路径/大小/哈希见 `round3/preflight-backup.json`。迁移前movie/hall/showtime=10/10/16，5组清场冲突报告保留，未移动或删除历史场次。V3/V4首次及重复执行后业务行数不变，稳定seat182条、ID和16653不变；证据 `migration-first.json`、`migration-repeat.json`、`V4-first.json`、`V4-repeat.json`。最终仍核查原182座完整。
- 自动化环境：JDK17、Maven3.9.11、本地缓存，业务测试H2 MySQL模式，Curator TestingServer及HTTP模拟服务。最终执行 `mvn -o -B -ntp -Dmaven.repo.local=<WORKSPACE>\_local_tools\m2 clean verify`，排期25、消费者2、协调器9，共36项，0失败/0错误，三个JAR成功；日志 `round3/clean-verify-terminal-race.log`。原23项均保留，旧零清场参数场景保留，新增默认15分钟测试；REST场景增加真实初始化/开售准备，没有删除原测试断言。
- 新用例：稳定座位/自动生成/不重编号、布局保护、清场、初始化与开售、停售、下架取消历史保留、取消失败/重试、无订单修改/有订单阻止、已核销异常、伪成功退款回执不完成、JSON字段顺序改变仍可幂等重放、修改过程中被取消后终态不被晚到错误复活、Mock全额退款/票券作废/去重、Leader停止新补偿任务。
- 实际容器环境：MySQL8.4.13、Nacos2.4.3、ZooKeeper3.9.7，订单是HTTP MOCK而非正式模块。启动 `docker compose -f docker-compose.yml -f compose.mock.yml -f compose.round3-mock.yml --profile apps --profile mock up -d --build` 后运行 `python scripts/round3_acceptance.py`。两轮完整业务验收PASS，证据 `acceptance-144645.json`、`acceptance-145635.json`：PENDING取消1、PAID全额模拟退款42.50、票券作废1，重复调用累计效果不增；失败保持CANCELLING，强停Leader后另一个实例接管完成；已开始/已结束场次保留，已核销异常MANUAL_REVIEW，不擅自退款。
- Nacos订单发现：`python scripts/round3_nacos_orders.py` 临时注册带心跳的cinema-order-service Mock，排期清空直连URL后通过LoadBalanced客户端初始化、开售、取消，恢复配置并注销实例；`nacos-orders-150259.json` PASS。真实注册发现不代表正式订单事务已集成。
- 持久幂等：`python scripts/round3_restart_replay.py` 实际重启排期JVM，同ID/旧版本/同请求返回相同场次版本与阶段回执，Mock效果不增；`restart-replay-151003.json` PASS。JSON字段顺序用结构比较，避免跨JVM Map排序误判。
- 默认保护：恢复unconnected、不允许MOCK、补偿关闭及dry-run后，实际initialize503、open409、mode仍NONE且不可售；全库FORMAL初始化数0，证据 `default-unconnected-guard.json`。故意保留未初始化/人工核对测试数据作为失败演示，不是真实订单退款失败。
- 失败与修复：`verify-1.log`记录H2不支持多ADD语法，拆分后原23项和新增测试均通过。Nacos初次持久注册因旧hostname peer无Leader而失败，日志/失败JSON均保留；先私有备份数据、核对单节点，通过官方维护接口恢复peer并固定hostname，未清空卷。`nacos-peer-recovery.json`及成功发现报告记录恢复结果。各次构建日志保留，不覆盖失败记录。
- 最终证据路径统一为 `docs/evidence/round3/`，包含Mock九服务健康、默认八服务健康、运行日志和交付审计。正式订单事务、持久退款与券作废、共享主库行锁/独立库冻结协议、认证授权和服务间身份仍需组员实现。没有宣称正式联调、跨服务强一致性或生产容量完成。


- 第三轮最终交付复核：`final-delivery-health.json` 记录最终36项构建部署后八服务全healthy、单Leader、默认初始化503且无FORMAL标记、原182座及迁移checksum不变；`delivery-audit.json`记录36项JUnit XML汇总、源码凭据扫描、文档链接和交付排除规则通过。


## 2026-11-29成员3最终完善

本轮在审查基线92a81332上保留原36项，成员3现65项全过，联合97项含4项原外部跳过；真实成员2可选实验102项含4跳过。真实JWT/ADMIN部分兼容及固定安全链阻塞已实测，未修改成员2/5源码，未承担全组最终组合。独立MySQL/Compose、迁移幂等、Nacos双实例、Sentinel限流/熔断/规则恢复、ZooKeeper断连/接管与Mock取消补偿的新证据见[本轮验收](member3/验收记录.md)、[完整交接](member3/成员3_完整技术与交接文档.md)。最终ZIP解压构建另有后置证据，旧历史记录均保留。
