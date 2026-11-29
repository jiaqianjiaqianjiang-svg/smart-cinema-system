# 智慧影院小组协作工程

六人软件架构课程项目，目标为高并发订票与检票系统。目前只集成蒋佳倩的排期、服务治理及协调实验，**尚未完成全组业务集成**。订单、认证、检票、前端和Kubernetes部署等待各负责人迁入，不生成空实现。

仓库：https://github.com/jiaqianjiaqianjiang-svg/smart-cinema-system

发布状态（2026-11-29）：公开仓库、三个初始分支和v0.3.0-jjq均已推送。GitHub云端Java17验证36项全部通过；匿名远程Clone构建36项通过，并使用独立.env/空数据卷完成八服务运行验收。main已配置PR及禁止强推/删除；因CI结果尚未关联PR，暂缓强制状态门禁以免锁住所有成员。CI通过来自真实手动触发；push/PR自动触发虽已配置，当前环境尚未观察到自动运行，需继续排查。完整记录见[第四阶段交付](docs/round4-delivery.md)，[首次真实CI](https://github.com/jiaqianjiaqianjiang-svg/smart-cinema-system/actions/runs/46227410922)。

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
frontend/                             仅职责说明，未迁入前端
database/init/                        空数据库初始化
database/migrations/                  V3/V4迁移
deploy/docker/                        实际Dockerfile
deploy/kubernetes/                    待负责人实现
docs/                                 契约、教程及脱敏真实证据
scripts/                              配置、验收、审计工具
.github/workflows/backend-ci.yml      Java17 Maven自动验证
```

Java17、Maven3.9.x、Spring Boot3.2.9、Cloud2023.0.3、Alibaba2023.0.3.4、JdbcTemplate。MySQL8.4.13、Nacos2.4.3、Sentinel1.8.8、ZooKeeper3.9.7。其他成员迁入先检查兼容性，不盲目升降级。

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

重新核实的JUnit为36项；CI使用H2、Curator测试服务器及HTTP模拟，不等于真实MySQL验收。后者独立保留证据。禁止删除/跳过测试获得通过。

main用于稳定答辩候选，integration联合调试，每人在本人feat分支开发→测试→提交→推送→PR到integration，联合验收后再PR到main。不要自动合并他人代码或强推。

- [Git初学者教程](CONTRIBUTING.md)、[代码助手约束](AGENTS.md)
- [架构](docs/architecture.md)、[集成候选基线](docs/group-integration-baseline.md)
- [接口契约](docs/integration-contract.md)、[业务规则](docs/business-rules.md)
- [数据库设计](docs/database-design.md)、[迁移](docs/database-migration.md)
- [端口](docs/port-allocation.md)、[部署](docs/deployment-guide.md)、[故障排查](docs/troubleshooting.md)
- [测试记录](docs/test-record.md)、[第四阶段交付](docs/round4-delivery.md)
- [公开范围](NOTICE.md)、[证据脱敏](docs/evidence/REDACTION.md)

v0.3.0-jjq是本次诚实建立的第三轮基线（原来无Git历史），保持旧根目录布局；main使用backend布局。历史证据保留真实结论，私人路径/地址已脱敏，历史命令不可直接照搬，当前命令以本README为准。
