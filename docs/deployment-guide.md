# 部署与集成环境

当前只集成蒋佳倩模块，未完成全组集成。schedule及兼容apps profiles启动当前八服务；mock必须显式覆盖。order/ticket/frontend/full仅规划，不生成假服务/空Maven模块。未知Compose profile可能只起基础设施，不能当完整系统；scripts/compose.py会拒绝这些未实现profile。

```powershell
mvn -f backend/pom.xml clean verify
docker compose --profile schedule up -d --build
docker compose --profile schedule ps
docker compose --profile schedule stop
```

Dockerfile在deploy/docker，构建上下文为仓库根，JAR来自backend各模块target。中间件和Java镜像保持固定版本。空数据卷执行database/init及加法V3/V4；已有卷先备份复核，禁止启动时自动执行破坏性迁移。

Mock实验：

```powershell
docker compose -f docker-compose.yml -f compose.mock.yml -f compose.round3-mock.yml --profile schedule --profile mock up -d --build
python scripts/round3_acceptance.py
```

验收会暂停/恢复本项目Leader，只在隔离测试库运行。正式部署停止Mock，回到基础配置；默认订单unconnected，模拟退款不能当正式集成成功。

每人独立项目名和数据库；集成环境从integration构建独立测试库，答辩从main与明确SHA构建。Redis/RabbitMQ、认证/检票/前端代码迁入并验收后，再由林航宇实现full/Kubernetes。当前不引入Jenkins或自动生产部署。
