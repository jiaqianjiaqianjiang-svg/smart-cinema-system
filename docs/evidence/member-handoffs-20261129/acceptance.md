# 成员交接导入实际验收记录

日期：2026-11-29；Windows / Java17.0.20.1 / Maven3.9.11。使用课程本地依赖缓存；所需新增公开依赖由Maven下载，没有将缓存或预编译bin JAR加入源码。原电影/场次数据库及Docker卷未修改。

## 实际命令与结果

| 命令/范围 | 实测结果 | 证据 |
| --- | --- | --- |
| ZIP内SHA256清单 | 成员2的55项、成员5的76项全部匹配 | import-provenance.json |
| mvn -f backend/pom.xml -Pteam-handoff -B -ntp clean verify | 10项目BUILD SUCCESS；总68项，64通过/4跳过，失败0/错误0 | team-clean-verify.log、fresh-junit-summary.json |
| python scripts/test_summary.py | 原36项全部通过，0跳过 | original-three-summary.json |
| 成员2新增来源 | 23项通过、3项缺少外部环境按原条件跳过 | fresh-junit-summary.json；原摘要member2/original-junit-summary.json |
| 成员5新增来源 | 5项通过、1项原@Disabled外部测试跳过 | fresh-junit-summary.json；原摘要member5/original-junit-summary.json |
| 新构建auth-service JAR dev/H2 HTTP，28992回环端口 | 15项HTTP检查通过，包含新增readiness与原14项检查 | member2/readiness/http-smoke.json、runtime.log |
| 新构建checkin-service JAR dev/H2，28993/38993回环端口 | 6项HTTP检查通过：健康、Shiro登录、核销、重复核销、历史查询、Prometheus | member5/readiness/http-smoke.json、runtime.log |

复核命令：`python scripts/test_summary.py --include-handoffs`。本机命令另用-Dmaven.repo.local指向被排除的课程缓存，不要求其他电脑使用个人磁盘路径。所有CINEMA_E2E_*环境变量在本次测试进程中清除，防止未授权消费真实订单/座位数据；未修改原测试条件或断言。

冒烟以原脚本为基础，只改变客户端启动/就绪控制：显式启用readiness、等待CommandLineRunner后才登录，回环绑定；检票dev演示关闭RabbitMQ监听器。本次在项目外独立smoke工作目录执行，--jar指向新构建的target JAR，--java指向Java17；脚本只停止自己创建的子进程，端口未占用检查保留。没有采用交接包bin产物冒充源码构建。

## 失败、修复与范围

首次认证启动因本次执行环境误给同端口管理设置独立address而失败，已从执行环境移除。首次检票登录发生在演示账号初始化前，返回500；根据CommandLineRunner生命周期改为等待readiness后，原业务断言通过。失败与重试分目录保留，见smoke-failure-and-recheck.json，不覆盖原包证据。

原交接摘要是历史证据；本次新报告从实际Surefire XML读取。H2/Mockito/内存并发夹具、开发HTTP示范不能证明真实MySQL事务、ES索引、RabbitMQ投递、正式订单退款或完整售票闭环已验证。4项外部测试明确跳过，没有标PASS。Java/resources/POM业务内容不改，Git按全仓约定统一LF；来源与实际公开文件摘要见import-provenance.json。
