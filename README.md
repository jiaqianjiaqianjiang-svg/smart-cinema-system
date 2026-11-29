# 智慧影院小组协作工程

成员3本轮最终完善入口（2026-11-29）：[简明TXT](docs/member3/3其他组员_使用与统一集成说明.txt)、[完整技术与交接文档](docs/member3/成员3_完整技术与交接文档.md)、[本轮验收](docs/member3/验收记录.md)。默认构建仍不依赖其他成员；真实安全组件仅可选实验，白名单/CORS/内部身份阻塞已如实列明。个人源码ZIP由`python scripts/package_member3.py`按允许清单生成在忽略的delivery目录，不上传公开仓库，不承担最终全组组合。

六人软件架构课程项目，目标为高并发订票与检票系统。目前包含蒋佳倩的排期与服务治理，并新导入成员2的认证/安全/日志组件、成员5的Shiro检票与搜索源码。**尚未完成全组业务联调**；新模块独立构建/演示，订单、前端和Kubernetes部署仍待负责人迁入。

仓库：https://github.com/jiaqianjiaqianjiang-svg/smart-cinema-system

此前发布基线（2026-11-29）：公开仓库、三个初始分支和v0.3.0-jjq均已推送。GitHub云端Java17验证36项全部通过；匿名远程Clone构建36项通过，并使用独立.env/空数据卷完成八服务运行验收。main已配置PR及禁止强推/删除；因CI结果尚未关联PR，暂缓强制状态门禁以免锁住所有成员。CI通过来自真实手动触发；push/PR自动触发虽已配置，当前环境尚未观察到自动运行，需继续排查。完整记录见[第四阶段交付](docs/round4-delivery.md)，[首次真实CI](https://github.com/jiaqianjiaqianjiang-svg/smart-cinema-system/actions/runs/46227410922)。

| 成员 | 职责 | 开发分支 |
| --- | --- | --- |
| 蒋佳倩 | 排期、Nacos、Sentinel、ZooKeeper | feat/jjq-schedule |
| 吕美玲 | 前端、Uni-app、ECharts、Nginx | feat/lml-frontend |
| 卢钰钰 | 认证、安全、Spring Security、测试 | feat/lyy-auth |
| 代光金 | 订单、占座、支付退款、Redis、RabbitMQ | feat/dgj-order |
| 李佳颖 | 检票、Shiro、Elasticsearch、Prometheus | feat/ljy-ticket |
| 林航宇 | Docker、Kubernetes、负载均衡 | feat/lhy-deploy |

初始建立main、integration、feat/jjq-schedule；其余分支由本人加入后从integration创建。所有者手动邀请Collaborators。

## 目录与版本

```text
backend/pom.xml                       三模块聚合入口
backend/cinema-schedule-service/       电影、影厅、物理座位、场次生命周期
backend/cinema-consumer-demo/          Nacos调用、Sentinel熔断实验
backend/cinema-coordinator/            LeaderLatch、对账/取消补偿、隔离Mock
backend/member2/                       认证服务、安全与日志公共模块（独立父POM）
backend/member5/                       Shiro检票、搜索与监控参考配置（独立父POM）
frontend/                             仅职责说明，未迁入前端
database/init/                        空数据库初始化
database/migrations/                  V3/V4迁移
deploy/docker/                        实际Dockerfile
deploy/kubernetes/                    待负责人实现
docs/                                 契约、教程及脱敏真实证据
scripts/                              配置、验收、审计工具
.github/workflows/backend-ci.yml      Java17 Maven自动验证
```

原三个模块保持Java17、Maven3.9.x、Spring Boot3.2.9、Cloud2023.0.3、Alibaba2023.0.3.4、JdbcTemplate。成员2/5保留其Boot3.3.5与原父POM，不强制统一BOM；正式接入仍须兼容验证。MySQL8.4.13、Nacos2.4.3、Sentinel1.8.8、ZooKeeper3.9.7。其他成员迁入先检查兼容性，不盲目升降级。

## 下载与运行

安装Git、JDK17、Maven3.9.x、Python3（脚本只用标准库）、Docker Desktop。Windows需WSL2引擎。按本人安装位置配置JAVA_HOME/PATH。

```powershell
git clone https://github.com/jiaqianjiaqianjiang-svg/smart-cinema-system.git
cd smart-cinema-system
git switch integration
java -version
mvn -version
python scripts/setup_env.py
mvn -f backend/pom.xml clean verify
python scripts/test_summary.py
docker compose --profile schedule up -d --build
docker compose --profile schedule ps
```

setup_env生成本人随机密码到被忽略的.env，已有.env不覆盖。默认端口占用时，在新目录首次配置用 `python scripts/setup_env.py --project-name smart-cinema-myname-dev --port-offset 10000`，宿主端口统一加10000，容器内部端口不变。不要用旧项目.env或卷。空卷自动初始化；已有库先备份，按迁移说明手动升级。

| 用途 | 默认地址 |
| --- | --- |
| Swagger | http://localhost:8081/swagger-ui.html |
| 排期readiness | http://localhost:8081/actuator/health/readiness |
| 消费者实际调用 | http://localhost:8082/demo/showtimes |
| 实例发现 | http://localhost:8082/demo/instances |
| Nacos控制台 | http://localhost:8848/nacos/ |
| Sentinel | http://localhost:8858/ |
| 协调器状态 | http://localhost:8083/internal/coordinator/status 、 http://localhost:8084/internal/coordinator/status |

Sentinel账号查看本人私有.env。Nacos本地演示未启用认证，管理/中间件仅绑定宿主回环地址，Compose显式启用隔离开发模式。当前配置不得直接部署公网；正式管理认证等待卢钰钰接入。

新场次默认NOT_OPEN，未接真实订单适配器不能正式初始化/开售。seatId属于排期；showtime_seat/锁/订单/真实退款属于订单模块。

```powershell
# 显式Mock实验，不代表正式订单集成
docker compose -f docker-compose.yml -f compose.mock.yml -f compose.round3-mock.yml --profile schedule --profile mock up -d --build
python scripts/round3_acceptance.py
docker compose logs --tail 100 schedule
# 停止基础配置，保留数据
docker compose --profile schedule stop
```

Mock覆盖启动后，停止也加相同的 `-f ... --profile mock` 参数，包含mock-orders。不使用down -v。schedule/apps已实现；order/ticket/frontend/full仅规划，`python scripts/compose.py full`会明确拒绝，完整系统尚不能启动。

## 开发与协作

Docker基础设施＋本机IDE调试见[开发教程](docs/development-guide.md)，包含容器消费者实际调用本机Java的步骤。IDEA导入backend/pom.xml，SDK17。scripts/run_local.py可加载.env启动同等Java进程。

默认三个模块JUnit为36项；本次可选联合构建68项，其中64项通过、4项真实外部测试按成员原设计跳过，失败/错误均0。CI采用同一联合profile，汇总跳过情况；H2、Curator和HTTP模拟不能替代真实MySQL/ES/MQ联调，禁止删测试或改断言换取通过。

main用于稳定答辩候选，integration联合调试，每人在本人feat分支开发→测试→提交→推送→PR到integration，联合验收后再PR到main。不要自动合并他人代码或强推。

- [Git初学者教程](CONTRIBUTING.md)、[代码助手约束](AGENTS.md)
- [架构](docs/architecture.md)、[集成候选基线](docs/group-integration-baseline.md)
- [接口契约](docs/integration-contract.md)、[业务规则](docs/business-rules.md)
- [数据库设计](docs/database-design.md)、[迁移](docs/database-migration.md)
- [端口](docs/port-allocation.md)、[部署](docs/deployment-guide.md)、[故障排查](docs/troubleshooting.md)
- [测试记录](docs/test-record.md)、[第四阶段交付](docs/round4-delivery.md)
- [公开范围](NOTICE.md)、[证据脱敏](docs/evidence/REDACTION.md)

v0.3.0-jjq是本次诚实建立的第三轮基线（原来无Git历史），保持旧根目录布局；main使用backend布局。历史证据保留真实结论，私人路径/地址已脱敏，历史命令不可直接照搬，当前命令以本README为准。


## 新导入的成员2与成员5

交接源码位于backend/member2和backend/member5；本轮仅导入与独立验收，尚未给排期服务接入正式Security链，也未把Shiro、票券/订单表直接合并。原Compose继续启动原八服务；full/ticket等不会因为源码到位就伪装成已部署。

```powershell
mvn -f backend/pom.xml -Pteam-handoff clean verify
python scripts/test_summary.py --include-handoffs
```

[完整导入与对接检查](docs/member2-member5-import.md)包含原包SHA、保留/排除文件、端口冲突、版本差异、构建/演示命令、实际测试与尚待确认的表/API边界。原ZIP和预编译产物保留在本机，仓库提供可从源码重建的工程及Markdown交接说明。
