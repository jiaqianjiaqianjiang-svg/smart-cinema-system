# 第二轮完善交付说明（2026-11-28）

## 完成范围

保持 Java 17、Maven、Spring Boot 3.2.9、Cloud 2023.0.3、Alibaba 2023.0.3.4 及 JdbcTemplate。没有重建工程、升级版本、实现售票系统或开发可视化页面。原有15项自动化测试保留，新增8项，共23项通过。

阶段一：字段长度、片长、行列、金额精度、新建未来时间与数据库 CHECK；公众/管理员查询分离；修改场次订单协调；压测工具默认8081、参数检查、状态计数和P95；默认关闭管理路由、显式开发模式；源码交付允许清单。

阶段二：seat 稳定 ID 设计、DTO 兼容及独立 SQL 草案。**草案未执行**，现有物理座位接口和表没有破坏性迁移。

阶段三：可选双实例共用真实 MySQL、相同Nacos服务名、响应头观察、共享数据读写、停机与恢复实测。

阶段四：真实 Sentinel DegradeRule 保护消费者下游调用，独立资源注入异常，验证正常、打开阻断、半开探测与恢复；Dashboard 临时修改和重启恢复实测。ticket-entry仍为预留，没有声称全局限流或生产容量。

阶段五：独立 Mock HTTP 对账，四类模拟订单按状态实际计算修复；请求去重、Leader唯一调用、正常停止/强制停止、ZooKeeper断连/恢复、停止新请求及readiness均验证。真实订单修复和持久事务仍归订单模块。

## 修改文件清单

以下路径均相对于项目根目录；按职责列出，便于代码审阅。

| 类别 | 修改/新增文件 |
| --- | --- |
| 排期 DTO/接口 | `cinema-schedule-service/src/main/java/cn/jjq/cinema/schedule/api/Models.java`、`AdminController.java`、`PublicController.java`、新增 `DevelopmentAccessFilter.java`、`InstanceHeaderFilter.java` |
| 排期业务/订单边界 | `service/ScheduleService.java`、`integration/OrderIntegrationPort.java`、`UnconnectedOrderAdapter.java` |
| 排期资源/测试 | `src/main/resources/application.yml`、`application-demo.yml`、`schema-h2.sql`；`src/test/resources/application.yml`、`ScheduleServiceTest.java` |
| 消费者 | `cinema-consumer-demo/pom.xml`；`DiscoveryDemoController.java`、`ConsumerExceptionHandler.java`；新增 `CallCircuit.java`、`CircuitExperimentController.java`、`CallCircuitTest.java` |
| 协调器 | `LeaderCoordinator.java`、`OrderReconciliationClient.java`、`ReconciliationScheduler.java`、`CoordinatorStatusController.java`；新增 `ZooKeeperHealth.java`、`MockOrderController.java` |
| 协调器资源/测试 | `application.yml`；新增 `application-mock-orders.yml`、`Round2CoordinatorTest.java`、`CoordinatorReadinessTest.java` |
| 数据库 | `database/init.sql`；新增 `database/migrations/V2__bounds.sql`、`database/drafts/seat_stable_id_DRAFT.sql`（仅草案） |
| 启动/交付 | `docker-compose.yml`、新增 `compose.dual.yml`、`compose.mock.yml`；`.env.example`、`.gitignore`；`.env`保留本机、不进入源码交付 |
| 工具 | `scripts/measure_sentinel.py`、`check_mysql.py`；新增 `round2_acceptance.py`、`source_manifest.py` |
| 文档 | README、api、architecture、nacos、sentinel、zookeeper、test-record、项目详细说明；新增 `round2-decisions.md`、`seat-compatibility.md`、本文；本轮证据目录 `docs/evidence/round2/` |

排期和协调器 Java 短文件名沿用原包路径。根目录外 `.scratch/cinema-jjq/002-第二轮完善.md` 仅为本地任务记录。

## 测试环境、命令和结果

环境：Windows + WSL2/Docker Desktop，Docker Engine/CLI29.9.3、Compose5.7.1、Java17、Maven3.9.11；MySQL8.4.13、Nacos2.4.3、ZooKeeper3.9.7、Sentinel1.8.8。自动化业务测试用H2，容器验收用真实共享MySQL，证据不混用。

### 自动化测试

项目目录执行（已配置本机工具PATH）：

```powershell
mvn -o -B -ntp '-Dmaven.repo.local=<WORKSPACE>\_local_tools\m2' clean verify
```

结果：排期15、消费者2、协调器6，共23项，0失败、0错误，三个JAR构建成功。日志 `docs/evidence/round2/clean-verify-delivery.log`。原有测试的固定日期换成相对未来日期，保持原断言，避免新建未来时间校验在日期变化后使旧测试失效。新增直接验证数据库拒绝负票价和结束不晚于开始。

### 实际容器验收

启动命令及profile切换见README。以下验收在增强配置启动并就绪后执行：

| 命令 | 实测结果 | 证据（docs/evidence/round2/ 下） |
| --- | --- | --- |
| `python scripts/round2_acceptance.py business` | 超长/超大片长/超大布局/非法金额/过去时间均400；正式关键字段修改503且旧值不变；下架后公众404、管理员仍能查到SCHEDULED场次 | business-132132.json |
| `python scripts/check_mysql.py --base-url http://127.0.0.1:8081` | 两部不同电影争同厅时段，201/409，各运行提交3条场次 | mysql-concurrency-rerun.json |
| MySQL尝试 `UPDATE hall SET rows_count=101 WHERE id=1` | ERROR3819，ck_hall_bounds拒绝；有效原行未改变 | mysql-invalid-check.log |
| `python scripts/round2_acceptance.py nacos` | 两实例注册；消费者12次调用分流；A写B读、B改A读相同；停止B只命中A；恢复后12次各6次 | nacos-131828.json |
| `python scripts/round2_acceptance.py circuit` | 正常200；3次异常；实际熔断阻断503且有degrade头；窗口后成功探测200并恢复 | circuit-131832.json |
| `python scripts/round2_acceptance.py dashboard` | 规则5→0，4次均429；重启后实际规则恢复5，正常200 | dashboard-132421.json |
| `python scripts/round2_acceptance.py mock` | 真实HTTP初次4/3/1；重放返回原结果、总修复效果仍3；正常stop与强制kill均接管；ZK断开观察后调用数28→28，readiness503；恢复后继续 | mock-132332.json |
| `python scripts/measure_sentinel.py --count 4 --workers 1 --delay-ms 300` | 200×4，错误0，P95=28.31ms | load-low.json |
| `python scripts/measure_sentinel.py --count 20 --workers 20` | 200×5、429×15，错误0，P95=146.09ms | load-high.json |
| `python scripts/measure_sentinel.py --count 0` | argparse以退出码2拒绝非法参数 | measure-invalid.txt |

容器日志 `runtime-acceptance.log`；增强配置十服务均healthy快照 `optional-ten-health.json`。压测数值只是这次本机端到端观测，不是生产容量或全局限流证明。

## 保留的失败与修复记录

本轮没有删除或覆盖上一轮证据。`full-maven-1.log` 保留首次熔断测试失败：阈值语义是超过count，改为count2后第三次异常触发，未削弱测试。后续full-maven-2和最终clean verify通过。

初次容器启动揭示readiness引用的贡献者名称不匹配，显式命名zooKeeper并增加Spring上下文测试。`mock-132214.json` 为故意重启时验收轮询未捕获HTTP连接重置造成的脚本失败，修正轮询后通过。`dashboard-132325.json` 为客户端刚重启后懒启动端口尚未提供规则，增加实际规则就绪等待后通过。空文件 `mysql-concurrency.json` 为容器重建过程中启动检查中断的首次输出，不能作为通过证据；有效结果是带rerun文件。日志及失败JSON均保留。

## 运行与交付状态

验收后停止可选 schedule-b 与 mock-orders，恢复默认八服务、消费者default profile和协调器dry-run；不清空MySQL，不删除数据卷，不改真实密码。最终健康快照另存本轮目录，管理接口依然仅为显式隔离开发模式。

`python scripts/source_manifest.py` 生成允许交付的路径清单，排除.env、target、工具、缓存，保留.env.example和真实证据；本次不创建压缩包。seat草案、待确认事项和失败测试日志也保留。token和密码只从本地环境配置读取，不写测试输出。

## 仍待其他组员确认

完整清单见 `round2-decisions.md`：代光金确认稳定seatId、showtime_seat归属、下架后售票/退款规则、已售场次修改流程、订单创建与排期版本冻结竞态、持久幂等协议和Nacos服务名；卢钰钰确认管理角色权限与服务间认证发行方式。

这些决策尚未被个人模块擅自定成正式协议；seat迁移、真实订单修复与正式Security集成都未宣称完成。默认无订单适配时关键修改/取消仍拒绝；Mock只提供可删除的实验适配。
