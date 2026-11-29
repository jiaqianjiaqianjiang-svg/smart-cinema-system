# 成员2与成员5交接源码导入

2026-11-29按仓库所有者要求核对并迁入两个交接包。本轮接收源码、交接文档和可复核证据，不代表全组业务已经联调，也不将成员测试夹具当成真实订单服务。

## 来源与位置

| 交接包 | 内容与新路径 | 保留的版本 |
| --- | --- | --- |
| member2-team-handoff-v1.0.0.zip | backend/member2：auth-service、cinema-security、cinema-observability | Java17、Boot3.3.5、原父POM和版本1.0.0 |
| member5-team-handoff-v1.0.0.zip | backend/member5：checkin-service、监控参考配置 | Java17、Boot3.3.5、Shiro3.0.2、原父POM和版本1.0.0 |
| 现有个人模块 | 原backend三个模块及排期数据/中间件 | Boot3.2.9、Cloud2023.0.3、Alibaba2023.0.3.4、JdbcTemplate不变 |

成员2包55项、成员5包76项文件摘要全部校验通过；压缩包SHA256、逐文件来源/公开摘要、排除原因见[evidence/member-handoffs-20261129/import-provenance.json](evidence/member-handoffs-20261129/import-provenance.json)。Java、resources和原POM业务内容未改；Git按全仓约定统一LF。迁移调整说明、Git忽略规则、外层聚合/验收工具，并修正冒烟脚本的readiness等待与回环绑定，见失败重试记录。成员2/5编号沿用交接包，不按README成员表的行号推断。

## 构建与本机演示

在公共仓库根目录执行，Java17、Maven3.9.x。默认构建仍只有原三个模块：

```powershell
mvn -f backend/pom.xml clean verify
python scripts/test_summary.py
# 连同成员2/5源码一起构建；不需要先向本机install私有JAR
mvn -f backend/pom.xml -Pteam-handoff clean verify
python scripts/test_summary.py --include-handoffs
```

team-handoff只增加reactor模块，成员父POM仍独立，未把两套Boot BOM混到同一个应用，也未给现有排期强行添加Security依赖。CI使用这个profile并汇总全部测试，保留未配置外部环境的跳过记录。正式兼容统一需负责人共同确认，不能把“都能编译”解释成已验证运行时混用。

单独构建可用 `mvn -f backend/member2/pom.xml clean verify` 或 `mvn -f backend/member5/pom.xml clean verify`。包内脚本以各成员目录为工作根；不要拿预编译bin JAR替代源码验收。

开发演示使用独立H2，关闭后不保留数据；所有固定演示账号/JWT密钥仅供显式dev/test，不是生产凭据。以下选择回环地址和避开现有端口：

```powershell
java -jar backend/member2/auth-service/target/auth-service-1.0.0.jar --spring.profiles.active=dev --server.address=127.0.0.1 --server.port=8092
# 另开终端；管理端口独立，避免原8082/18082冲突
java -jar backend/member5/checkin-service/target/checkin-service-1.0.0.jar --spring.profiles.active=dev --server.address=127.0.0.1 --server.port=8093 --management.server.address=127.0.0.1 --management.server.port=18093
```

这不是正式MySQL/ES/RabbitMQ部署。保持原Compose与数据库不变，新增模块暂未加入根Compose、Nacos或full profile。正式环境从密钥管理/私有环境注入DB_PASSWORD、JWT_SECRET等配置，不复制演示值。认证GET /actuator/health在8092；检票health与Prometheus在管理端口18093。

## 检查发现与待联调项

| 项目 | 已核对事实 | 对接前需要完成 |
| --- | --- | --- |
| 鉴权 | 成员2为Spring Security/JWT，成员5独立Shiro | 不在检票进程叠加cinema-security；统一cinema_user、BCrypt和CHECKER身份 |
| 排期URL | 安全组件默认denyAll，仅开放给定电影/场次路径 | 核对/api/cinemas、/api/halls、场次详情/稳定座位及/internal；协调现有开发过滤器、内部token和readiness |
| 依赖 | 排期3.2.9，交接模块3.3.5 | 集成安全starter到排期前实测依赖与Cloud/Alibaba兼容；本次不升降级 |
| 端口 | 原auth8081、checkin8082、管理18082与现有服务冲突 | 演示覆盖为8092/8093/18093；正式配置由部署负责人统一 |
| 内部搜索 | Shiro配置/internal/**为anon，交接要求仅集群内可达 | 正式部署前补服务间认证或严格网络隔离；不可把原配置直接映射公网 |
| 检票登录异常 | 首次冒烟的账号未就绪时UnknownAccountException实际返回500；现有控制器未统一捕获该异常 | 成员5需确认未知账号/错误凭证的401语义，并补未登录、错误角色等HTTP测试；本次6项检票冒烟不包含这些负向鉴权场景 |
| 数据归属 | 排期seat/showtime，认证cinema_user，检票ticket/checkin_record/outbox_event | 与订单负责人确认票券、退款作废和outbox表/事件合同，禁止重复建表或改别人表 |
| 搜索和监控 | ES历史检索及Prometheus参考配置已提供 | 核销事实读MySQL主库；真实ES/MQ、监控访问限制和Nacos注册尚待联调 |

成员2默认3项外部订单测试因缺少真实环境跳过；成员5的1项外部测试保留原@Disabled。未删除/放宽这些测试。检票并发单元测试使用其本地夹具，不代表已验证真实数据库并发事务。

## 原始交接产物与证据

原ZIP、bin/JAR、Word/PPT和完整原始运行日志仍在本机交接材料中保留，未放入公开源码。包内Markdown包含报告与交接正文；原始JUnit/HTTP摘要已导出到本次证据目录，并标明是成员历史记录。原文中“没有提供JAR/报告”等描述与实际包内容不一致，应以校验清单和本次重新构建为准，不据此编造新结论。

本次实际构建/冒烟的环境、命令、通过与跳过数量，将记录在[本次验收](evidence/member-handoffs-20261129/acceptance.md)。源码导入在个人分支提交并发起到integration的PR，main保留稳定基线，正式联合验收后再评审合并。

另附本机交接材料的可读文本：[成员2全组使用TXT副本](../backend/member2/docs/GROUP-USAGE-FROM-TEXT.md)、[成员5交接Word文字副本](../backend/member5/docs/HANDOFF-FROM-WORD.md)。保留原内容及历史阶段说明，未将原Office的个人元数据发布到仓库。
