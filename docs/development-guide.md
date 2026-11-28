# 独立开发与IDE调试

每人独立Clone、.env和数据库/卷，不要求别人在线。backend/pom.xml聚合三个真实模块；模块是一份代码，实例是运行进程，协调器A/B是同模块两实例。Maven构建/测试，JAR由Java运行，Docker封装运行环境。

## 模式A：全Docker

先用java -version、mvn -version确认17和Maven3.9.x；配置本人JAVA_HOME/bin，不照搬个人盘符。IDEA打开backend/pom.xml为Maven工程，SDK与Maven Runner均选17。

```powershell
python scripts/setup_env.py
mvn -f backend/pom.xml clean verify
docker compose --profile schedule up -d --build
docker compose --profile schedule ps
```

setup_env从.env.example创建随机本地密码，已有.env不会覆盖；也可自行复制模板并改密码。空卷才初始化，已有库先备份迁移。Swagger为 http://localhost:8081/swagger-ui.html 。新场次NOT_OPEN，未接订单不能伪装初始化；Mock只在显式覆盖配置中使用。

## 模式B：Docker基础设施 + 本机Java

先完成.env和JAR构建。以下命令也适用于没有启动过模式A的新目录：

```powershell
docker compose up -d mysql nacos sentinel-dashboard zookeeper
docker compose --profile schedule up -d --build consumer
docker compose --profile schedule stop schedule
docker compose exec -T consumer getent ahostsv4 host.docker.internal
python scripts/run_local.py schedule --discovery-ip 上一步第一列IP
```

本机数据库用127.0.0.1:3306、Nacos8848/gRPC9848、Sentinel8858、ZooKeeper2181；容器间用mysql:3306、nacos:8848等服务DNS。run_local只在子进程环境加载私有密码，不打印。

Nacos注册IP必须容器可达，不能把127.0.0.1注册给容器消费者。使用NACOS_DISCOVERY_IP/PORT指定宿主实际地址/端口，Sentinel回调使用SENTINEL_CLIENT_IP（命令端口8719）。Windows防火墙需允许该Java的私有网络端口。仅注册成功不代表调用可达，必须检查消费者实际响应。

| 模块 | Main class | 本机环境变量 |
| --- | --- | --- |
| 排期 | cn.jjq.cinema.schedule.ScheduleApplication | DB_URL/USER/PASSWORD、SCHEDULE_PORT、NACOS_SERVER_ADDR、NACOS_DISCOVERY_IP/PORT、SENTINEL_DASHBOARD/CLIENT_IP、CINEMA_ADMIN_DEVELOPMENT_ENABLED=true |
| 消费者 | cn.jjq.cinema.consumer.ConsumerApplication | CONSUMER_PORT、NACOS_SERVER_ADDR |
| 协调器 | cn.jjq.cinema.coordinator.CoordinatorApplication | COORDINATOR_PORT/INSTANCE_ID、ZK_CONNECT、RECONCILE_DRY_RUN=true |

IDEA Run/Debug Configurations填写上述环境变量、本人.env密码，Working directory选仓库或模块目录。点击Debug，在Controller/ScheduleService行号旁设断点，用Swagger请求触发，再Step Over检查参数、调用栈；不要提交运行配置或含密码截图。Java代码包名保持不变。

容器消费者保留运行，调用 /demo/instances，再调用 /demo/showtimes，检查X-Schedule-Instance=local-ide-demo。本轮真实混合验证结果见test-record。停止本机Java后 `docker compose --profile schedule start schedule`，等健康并再次检查发现与调用。

可运行 `python scripts/hybrid_acceptance.py --output 本人新证据文件.json` 自动确认消费者实际HTTP响应及本机实例头；切换期间Nacos/LoadBalancer旧实例缓存可能短暂失败，脚本会等待刷新。本轮Windows实测成功见evidence/round4/hybrid-call.json，报告中私网IP为脱敏示例，不可照搬；须用自己容器解析出的host.docker.internal地址。

## 数据库、日志与代码生效

```powershell
docker compose logs --tail 100 schedule
docker compose logs --tail 100 coordinator-a coordinator-b
docker compose exec mysql sh
mvn -f backend/pom.xml test
mvn -f backend/pom.xml clean verify
python scripts/test_summary.py
```

容器内连接数据库使用环境变量，不把真实密码写聊天/命令记录。IDEA右键JUnit运行；测试时区固定Asia/Shanghai。修改后重启本机Java；容器须先重新构建JAR再up --build，改源码不会自动改变旧镜像。

## 隔离端口和环境

`python scripts/setup_env.py --project-name smart-cinema-myname-dev --port-offset 10000` 用于新目录，8081变18081、3306变13306、8848/9848变18848/19848，内部端口不变。脚本同步Compose映射和验收脚本偏移，已有.env不覆盖。

个人开发、integration测试、main答辩使用不同项目名/数据卷；默认禁止删卷。stop停止，重建保留数据，不加down -v。遇错看troubleshooting，不随意覆盖其他成员配置。
