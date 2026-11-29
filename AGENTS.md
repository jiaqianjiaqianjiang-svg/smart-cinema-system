# 共享代码助手约束

先读README、docs/development-guide.md、integration-contract.md和现有源码。保持Java17、Boot3.2.9、Cloud2023.0.3、Alibaba2023.0.3.4及JdbcTemplate。

| 成员 | 职责 | 分支 |
| --- | --- | --- |
| 蒋佳倩 | 排期及Nacos/Sentinel/ZooKeeper | feat/jjq-schedule |
| 吕美玲 | Uni-app/ECharts/Nginx前端 | feat/lml-frontend |
| 卢钰钰 | 认证、安全、JUnit/Logback | feat/lyy-auth |
| 代光金 | 订单、占座、支付退款、Redis/RabbitMQ/读写分离 | feat/dgj-order |
| 李佳颖 | 检票、Shiro/Elasticsearch/Prometheus | feat/ljy-ticket |
| 林航宇 | Docker/Kubernetes/统一部署 | feat/lhy-deploy |

1. 修改前检查分支/工作区，fetch并检查冲突，不能覆盖未提交修改。本人分支完成任务，测试、文档、commit、push后返回SHA和修改清单。通过PR进入integration，联合验证后再审查main，不自动合并main。
2. 不擅自重构、接管别人代码、改公共API或数据库归属，不随意升级依赖。跨成员影响先提出具体兼容方案，未迁入模块不生成空Maven模块或假实现。
3. 取得本人公开许可后才纳入贡献。不得提交.env、密码、Token、个人路径、敏感日志、target、工具、缓存、IDE私有配置。推送前运行 `python scripts/publication_audit.py --history`，截图人工检查。
4. 不删除测试/历史证据、不伪造CI、H2/MySQL或Mock/正式集成结果。完整门禁 `mvn -f backend/pom.xml clean verify`，修改前后验证实际影响。
5. 不清空数据库/卷。迁移先备份复核，已应用SQL不修改，新增编号需统一分配。排期不写订单表，协调器不直接修改订单退款。
6. 不强推、不擅自删别人模块，不高频自动提交临时编辑。冲突保持双方业务含义，不能确认时找模块负责人。

首次明确授权的稳定基线导入可以初始化main/tag；不伪造更早历史。后续代码修改按个人分支流程执行。


2026-11-29交接导入补充：backend/member2（认证/安全/日志）与backend/member5（独立Shiro检票）保留成员自己的Boot3.3.5父POM；上面的3.2.9基线约束针对原三个模块，不要为统一而擅自改新成员版本。联合检查用 `mvn -f backend/pom.xml -Pteam-handoff clean verify` 和 `python scripts/test_summary.py --include-handoffs`，默认构建仍为原三模块。先读docs/member2-member5-import.md，保持Shiro与Security进程边界，不自动执行新增成员SQL或接入正式业务。组员原外部测试跳过状态必须如实保留，不能标成全组集成通过。
