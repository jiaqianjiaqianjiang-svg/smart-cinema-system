# 蒋佳倩：影院排期与服务治理

独立 Maven 多模块项目，包含电影/影厅/场次排期、Nacos 注册发现、Sentinel 流控和 ZooKeeper 对账选主。与订单服务相关的座位占用和真实修复采用接口预留。

**当前为第三轮业务版本。** 先读 [本轮交付](docs/round3-delivery.md)、[业务规则](docs/business-rules.md)、[内部契约](docs/integration-contract.md) 和 [数据库迁移](docs/database-migration.md)。第二轮记录保留作历史对照；初始化、开售和下架规则以第三轮为准。

第一次了解项目请先阅读 [项目详细说明](docs/项目详细说明.md)，包含源码导读、业务流程、启动和答辩演示步骤。

## 模块

| 模块 | 职责 | 默认端口 |
| --- | --- | --- |
| `cinema-schedule-service` | 电影、影院、影厅、场次排期 | 8081 |
| `cinema-consumer-demo` | Nacos 服务发现调用演示 | 8082 |
| `cinema-coordinator` | ZooKeeper 选主和对账调度 | 8083 |

## 版本基线

Java 17、Spring Boot 3.2.9、Spring Cloud 2023.0.3、Spring Cloud Alibaba 2023.0.3.4。版本由根 `pom.xml` 固定，后续模块依赖通过 BOM 管理。Spring Cloud Alibaba 官方将 2023.x 对应到 Spring Cloud 2023 和 Spring Boot 3.2.x。

## 从空环境启动

需要 Java 17、Maven 3.9.x、Docker Desktop/Compose（Windows 需要 WSL 2）。在项目目录复制 `.env.example` 为 `.env`，修改 MySQL 与 Sentinel Dashboard 密码。`.env` 已被忽略，不要上传。

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
mvn clean package
docker compose up -d mysql nacos zookeeper
docker compose up -d sentinel-dashboard
docker compose --profile apps up -d --build schedule consumer coordinator-a coordinator-b
```

MySQL 首次创建数据卷时自动执行 `database/init.sql`。可先只启动 `mysql nacos zookeeper`，再启动 Dashboard，最后启动应用，避免同时初始化造成内存压力。默认接口：排期 `http://localhost:8081`，消费者 `http://localhost:8082`，协调器 A/B `http://localhost:8083/8084`，Nacos `http://localhost:8848/nacos`，Sentinel Dashboard `http://localhost:8858`。健康检查为各应用的 `/actuator/health`。

宿主机独立运行：为排期设置 `DB_URL`、`DB_USER`、`DB_PASSWORD`，Nacos 地址由 `NACOS_SERVER_ADDR` 指定，ZooKeeper 地址由 `ZK_CONNECT` 指定。然后分别执行 `mvn -pl cinema-schedule-service spring-boot:run`、`mvn -pl cinema-consumer-demo spring-boot:run`、`mvn -pl cinema-coordinator spring-boot:run`。无 MySQL 时，仅隔离演示可用 `mvn -pl cinema-schedule-service -Dspring-boot.run.profiles=demo spring-boot:run` 启动 H2 内存库。

测试：`mvn test`。OpenAPI JSON：`/v3/api-docs`；Swagger UI：`/swagger-ui.html`。

Compose 的 `schedule` 服务启动且 `/actuator/health` 为 `UP` 后，可运行 `python scripts/check_mysql.py` 验证 MySQL 实库上的电影查询、不同电影同厅并发冲突、相邻时段及跨厅排期。每次脚本会留下两个以“MySQL 并发验收”开头的测试电影、两个独立影厅和三条场次，便于重复运行；运行前确认服务未启用 H2 `demo` 配置。

本地开发的真实凭据放 `.env`，不要放入源码或提交材料。`_local_tools` 是本机下载工具区，不属于项目。

管理接口目前**没有认证**，仅用于隔离的课程开发环境，不能对公网开放。取消/下架会先关闭销售并进入持久化取消流程；没有订单适配器时保留CANCELLING，不虚假标记退款完成。H2独立课堂Mock与HTTP实验均明确标记MOCK，不能当正式订单集成。`GET /api/showtimes/{id}/seats` 返回 501，表示座位占用状态必须由未来订单服务提供。影厅物理布局请用 `GET /api/halls/{id}/seats`。

详细说明：`docs/api.md`、`docs/nacos.md`、`docs/sentinel.md`、`docs/zookeeper.md`、`docs/architecture.md`、`docs/versions.md`。

## 状态

测试的命令、环境与实际结果见 `docs/test-record.md`。MySQL 8.4 并发校验、Nacos 发现、Sentinel Dashboard 规则、ZooKeeper 双实例选主，以及八服务 Compose 启动均已实测。演示结束后可运行 `docker compose --profile apps down` 停止容器；该命令保留数据库与中间件数据卷。


## 第二轮完善（2026-11-28）

新增参数与 CHECK 约束、公众/管理员查询区分、修改场次订单协调边界；管理路由默认关闭，Compose 明确启用隔离开发模式并只映射本机端口。正式安全集成见 [待确认事项](docs/round2-decisions.md)。源码交付不含 `.env`、target 或工具，运行 `python scripts/source_manifest.py` 查看允许清单，不自动创建压缩包。

普通电影接口只返回 ACTIVE；普通场次只返回上架电影的未开始 SCHEDULED 场次。管理查询 `/api/admin/movies`、`/api/admin/showtimes` 可查全部状态。下架不删除已有场次/订单。真实模式关键字段修改默认 503；显式 H2 demo 配置允许演示。已有 MySQL 数据卷不会因修改 init.sql 自动升级；已在本机执行非破坏性 CHECK 迁移，其他旧环境先检查约束名与存量合法性再执行 `database/migrations/V2__bounds.sql`（仅一次）。

可选共享 MySQL 双排期演示（第二实例为 8085，8084 是协调器 B）：

```powershell
docker compose -f docker-compose.yml -f compose.dual.yml --profile apps --profile dual up -d --build
```

熔断与 HTTP Mock 对账的独立实验配置：

```powershell
$env:CONSUMER_PROFILES='governance-demo'
docker compose -f docker-compose.yml -f compose.dual.yml -f compose.mock.yml --profile apps --profile dual --profile mock up -d --build
python scripts/round2_acceptance.py business
python scripts/round2_acceptance.py nacos
python scripts/round2_acceptance.py circuit
python scripts/round2_acceptance.py mock
python scripts/round2_acceptance.py dashboard
```

验收脚本会暂时停止/恢复本项目服务并生成独立证据，仅在隔离开发环境运行。双实例覆盖文件使用 Compose `!override`（需支持该标签的 Compose，当前本机版本支持）。mock-orders 是可删除的内存模拟器，只在可选配置中启动；真实订单仍由其他成员实现。Mock 重启会丢失模拟状态和去重记录。

恢复默认八服务与 dry-run：

```powershell
docker compose -f docker-compose.yml -f compose.dual.yml -f compose.mock.yml --profile apps --profile dual --profile mock stop schedule-b mock-orders
Remove-Item Env:CONSUMER_PROFILES -ErrorAction SilentlyContinue
docker compose --profile apps up -d --no-build
```

[第二轮交付说明](docs/round2-delivery.md) 汇总修改文件、命令、证据与待确认项；[座位兼容设计](docs/seat-compatibility.md) 及独立 SQL 草案尚未执行。

## 第三轮：稳定座位和业务流程

已有MySQL数据卷必须先备份并应用V3、V4，见 database-migration.md；不能指望重新up自动迁移。空卷才会顺序执行01-init/02-v3/03-v4。正式seatId已经实施，showtime_seat仍归订单模块。

新场次NOT_OPEN/version0。管理员调用 initialize（operationId+当前version），成功后仍NOT_OPEN；再调用open，版本及初始化有效且未到停售时间才开售。公众只展示可售场次；管理员/内部保留历史。操作根ID通过X-Operation-Id传递、响应回传；取消/下架可能202，进度须查 `/api/admin/operations/{id}`。

默认八服务仍使用unconnected订单适配，不伪造订单处理。真实对接配置 ORDER_TRANSPORT=http、ORDER_SERVICE_NAME=cinema-order-service 及双方Bearer配置；默认走Nacos服务名。真正的订单事务和鉴权仍需对应成员实现。

独立HTTP Mock与Leader补偿实验：

```powershell
docker compose -f docker-compose.yml -f compose.mock.yml -f compose.round3-mock.yml --profile apps --profile mock up -d --build
python scripts/round3_acceptance.py
# 额外验证真实Nacos发现订单Mock；会临时注册并清理测试实例
python scripts/round3_nacos_orders.py
```

验收会对本项目Leader做一次强制停止并恢复，只在隔离环境运行。Mock按订单金额快照全额模拟退款并作废模拟票券，回执/场次仍标记MOCK；它不是真实支付、订单或售票系统。已核销测试留下MANUAL_REVIEW用于说明异常，不自动擅自退款。

恢复默认安全模式：

```powershell
docker compose -f docker-compose.yml -f compose.mock.yml -f compose.round3-mock.yml --profile apps --profile mock stop mock-orders
docker compose --profile apps up -d --no-build
```

默认36项自动化测试通过；原23项保留，旧零清场参数场景在测试配置中保留，新增测试验证默认15分钟。源码交付不含.env、target、私有数据库/Nacos备份及工具；不自动打包。
