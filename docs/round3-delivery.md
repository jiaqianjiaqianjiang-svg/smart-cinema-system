# 第三轮交付：业务闭环与小组集成准备

日期：2026-11-28。保持三个模块、Java17、Spring Boot3.2.9、Cloud2023.0.3、Alibaba2023.0.3.4、JdbcTemplate。未开发前端、完整订单/售票系统或正式认证系统。

## 完成内容

1. 正式实施V3/V4：稳定seatId、座位唯一约束、存量回填、销售与业务状态、版本、持久操作/目标/阶段回执。迁移前备份，首次/重复执行保持原业务行与座位ID。
2. 新厅同步建座位，布局变更保留ID、停用而不删除，有关联场次仍采用保守禁止布局变更。新默认50行/50列/总500座、片长600、清场15、提前5分钟停售、Asia/Shanghai。
3. 新场次NOT_OPEN，初始化与开售分开；NONE/MOCK/FORMAL标签和版本有效性明确，默认无订单适配器不能初始化或开放售票。
4. 下架电影会将未开始场次推进CANCELLING/CLOSED，冻结销售、调用订单取消/全额模拟退款/作废模拟券；回执不可靠或失败不标CANCELLED。已开场、已结束记录保留。
5. 无订单修改需冻结、重校验与重新初始化；有订单拒绝直接修改，走取消退款后重建。操作ID支持请求复用检测、进度、重试和被取消流程取代的状态。
6. 订单HTTP客户端默认支持Nacos服务名 cinema-order-service，提供Bearer配置；当前正式订单模块仍未接入。独立Mock按实际状态与paidAmount计算结果，保持实验隔离。
7. ZooKeeper Leader新增取消补偿，复用现有选举/连接状态；不写订单库，失去领导权后不主动发下一任务。已有HTTP不能强行撤回，需对端事务幂等。

## 修改文件清单

路径相对项目根；Java短文件名位于对应模块原包路径。

| 类别 | 修改/新增 |
| --- | --- |
| 数据库 | 新增 `database/migrations/V3__stable_seats_lifecycle.sql`、`V4__operation_results.sql`；旧草案保留、不作部署脚本 |
| 排期入口/接口 | `ScheduleApplication.java`、`api/Models.java`、`AdminController.java`；新增 `InternalController.java`、`InternalAccessFilter.java` |
| 排期服务 | `service/ScheduleService.java`；新增 `BusinessRules.java`、`ShowtimeLifecycleService.java`、`ShowtimeMaintenance.java` |
| 订单边界 | `integration/OrderIntegrationPort.java`、`UnconnectedOrderAdapter.java`；新增 `OrderContracts.java`、`HttpOrderAdapter.java` |
| 依赖 | `cinema-schedule-service/pom.xml` 复用BOM加入已有体系的LoadBalancer；无版本升级 |
| 资源与原测试 | `schema-h2.sql`、`application-demo.yml`、`src/test/resources/application.yml`、`ScheduleServiceTest.java`；新增 `Round3BusinessTest.java` |
| 协调器 | 新增 `CancellationCompensator.java`、`MockShowtimeOrdersController.java`、`Round3MockTest.java`、`CancellationCompensatorTest.java`；保留原LeaderLatch/对账实现 |
| 部署 | `docker-compose.yml`；新增 `compose.round3-mock.yml`、`compose.round3-nacos-mock.yml`；`.env.example` 增加可选配置，真实.env保留 |
| 工具 | 新增 `backup_round3.py`、`migrate_round3.py`、`round3_acceptance.py`、`round3_nacos_orders.py`、`round3_restart_replay.py`；旧 `check_mysql.py`、`round2_acceptance.py` 适配新业务状态/清场规则 |
| 新文档 | `integration-contract.md`、`business-rules.md`、`database-migration.md`、`database-design.md`、本文 |
| 更新文档 | README、api、architecture、nacos、zookeeper、test-record、项目详细说明；旧座位设计/第二轮决策标注为历史版本 |
| 本地任务/证据 | 根工作区 `.scratch/cinema-jjq/003-第三轮业务集成.md`；新增 `docs/evidence/round3/`，历史证据未覆盖 |

## 数据库变更与保留证明

迁移前movie/hall/showtime为10/10/16。私有mysqldump位于项目外 `_local_tools/cinema-backups/`，路径、大小和SHA-256记录在 `preflight-backup.json`；不进入源码交付。

复核发现5组旧场次不满足15分钟清场，保留原记录并报告，未自动改期或删除。未发现超限布局。V3首次与重复执行后仍为10/10/16，seat182条、ID和16653；V4同样可重复。证据 `migration-first.json`、`migration-repeat.json`、`V4-first.json`、`V4-repeat.json`。

验收后新增的是隔离测试电影/影厅/场次，全部保留；最终核查原182个seatId仍在、ID和仍16653，FORMAL初始化数为0。未建立showtime_seat，也没有操作正式订单/票券表。回滚与兼容规则见 database-migration.md。

## 自动化测试

环境：Windows、JDK17、Maven3.9.11，本地Maven缓存；业务测试为H2 MySQL兼容模式，Curator测试使用TestingServer，不能把它们说成MySQL实测。

```powershell
mvn -o -B -ntp '-Dmaven.repo.local=<WORKSPACE>\_local_tools\m2' clean verify
```

最终结果：排期25、消费者2、协调器9，共 **36项，0失败、0错误**，三个JAR构建成功。日志 `clean-verify-terminal-race.log`。

原23项保留。旧“零清场时相邻合法”参数化场景显式配置clearance=0；新增默认15分钟测试，不改运行默认值。原REST可售查询增加显式初始化/开售准备，原断言目的保留。H2清理只用于测试库，包含新关联表；没有清空真实MySQL。

新增覆盖：稳定ID/自动建座位/布局保护、15分钟冲突、初始化与开售、停售、取消失败持久状态/重复处理、下架历史保留、无订单修改/有订单拒绝、已核销异常、伪成功回执拒绝、持久请求JSON字段顺序重放、计算退款/作废与重复效果、Leader丢失停止新补偿请求、修改途中取消后终态不被晚到失败复活。

## 真实MySQL与Docker验收

环境：Docker Engine29.9.3/Compose5.7.1；MySQL8.4.13、Nacos2.4.3、ZooKeeper3.9.7；订单端是独立HTTP MOCK，不是正式集成。

```powershell
docker compose -f docker-compose.yml -f compose.mock.yml -f compose.round3-mock.yml --profile apps --profile mock up -d --build
python scripts/round3_acceptance.py
python scripts/round3_nacos_orders.py
python scripts/round3_restart_replay.py
```

所有以下证据在 `docs/evidence/round3/`：

| 项目 | 实测结果 | 证据 |
| --- | --- | --- |
| 全流程、重复下架、故障补偿 | 新厅6座稳定；未初始化不可售；12:14冲突、12:15可排；初始化MOCK后开售；失败CANCELLING；强停Leader后接管完成；退款/作废各一次；已开场/已结束保留；有订单修改拒绝；已核销MANUAL_REVIEW | acceptance-144645.json、acceptance-145635.json |
| 全额模拟退款 | 1个PENDING取消、1个PAID退款42.50、1个券作废；已取消/已退款跳过；重复请求累计效果不增加 | 同上mockEffects与orderDetails/阶段回执 |
| 修改失败被取消取代 | 有订单不改原电影/厅/时间/票价；随后取消成功，原未完成修改记SUPERSEDED | acceptance-145635.json |
| 真正Nacos发现订单Mock | 临时cinema-order-service实例、实际LoadBalanced初始化/开售/取消；恢复直连并注销测试实例 | nacos-orders-150259.json |
| 跨排期JVM重启重放 | 同operationId+旧版本+同请求，重启后返回相同场次版本/阶段回执，Mock效果不增 | restart-replay-151003.json |
| 默认安全模式 | 无订单适配器initialize503、open409、mode仍NONE、不可售；全库FORMAL初始化数0；旧seat完整 | default-unconnected-guard.json |
| 健康与日志 | Mock九服务/恢复八服务健康、一个Leader、默认dry-run；实际日志保留 | mock-nine-health.json、final-eight-health.json、runtime-final.log、final-baseline.log、final-delivery-health.json、final-delivery.log |

## 失败记录和修复

- `verify-1.log`：H2不支持MySQL式多ADD写法，拆分H2 DDL后 `verify-2.log` 原23项通过；新增用例后 `verify-3.log` 33项通过，最终增加边界/重放保护到36项。没有删除失败测试或降低运行规则。
- 持久请求比较从原始JSON字符串改为结构比较，避免不同JVM Map顺序不同导致同ID误判；新增用例和实际重启重放验证。
- Nacos订单发现初次持久注册失败：现有数据卷保存旧容器hostname的Raft peer，无Leader；日志 `nacos-first-failure.log`、`nacos-orders-145809.json`。切换临时注册时还遇到空测试元数据类型冲突，失败JSON保留。
- 已先复制Nacos数据到私有目录，核对仅单节点，使用官方维护接口恢复当前peer、清理自己创建的空测试元数据；没有清空卷。Compose固定hostname为cinema-nacos避免再次漂移。恢复证据 `nacos-peer-recovery.json`，随后临时注册+心跳与订单发现实际通过。不是生产多节点故障恢复承诺。

## 最终运行和交付

已停止Mock并恢复默认八服务：订单unconnected、不接受MOCK结果、补偿关闭、原对账dry-run。保留故意创建的MANUAL_REVIEW和未初始化测试记录以展示失败行为；它们不是未报告的真实退款失败。真实.env、MySQL数据卷和所有旧证据保留。

源码清单通过 `scripts/source_manifest.py` 生成，排除.env、target、工具和项目外备份，保留.env.example与真实证据；不创建压缩包。最后执行凭据扫描与文档链接检查，见本轮 delivery-audit.json。

## 仍需组员实现

代光金：正式showtime_seat初始化/占用、订单创建、持久冻结门、同主库行锁或独立库冻结补偿协议、事务性取消/模拟退款/票券作废、持久请求摘要/回执/异常审批、真实对账、服务名最终统一。卢钰钰：管理权限与服务间身份签发/校验/轮换，替换开发访问模式。其他成员按稳定seatId及订单快照读取历史票面，不依赖当前布局重建历史。

本轮已提供可运行的排期协调端和隔离Mock，**未宣称正式订单联调、跨服务并发一致性、真实支付退款、生产容量或正式认证已经完成**。完整接口、错误码、幂等语义及共享/独立数据库方案见 integration-contract.md。
