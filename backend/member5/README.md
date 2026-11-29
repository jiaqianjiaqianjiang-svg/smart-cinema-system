> 公共仓库导入说明（2026-11-29）：本目录保留成员交接源码及原父POM（Boot 3.3.5），下文是原交接说明。bin/JAR、Office和原始日志仍在本机原压缩包，不随公共源码发布；涉及这些产物的历史说明不可直接照搬。当前构建命令、建议端口和新旧测试证据见 [统一导入说明](../../docs/member2-member5-import.md)。尚未接入排期的正式鉴权或全组订单/检票链路。

# 成员5 · 检票与搜索模块（team handoff）

对应小组分工：李佳颖｜检票与搜索｜Shiro + Elasticsearch + Prometheus。

本目录按成员2 `member2-team-handoff-v1.0.0.zip` 的组织方式整理：**父 POM + 单服务模块 + 文档 + 脚本 + 证据说明 + 可复现打包**。

## 模块边界

- 只提供独立检票管理端 `/ticket-admin/api/**`，由 **Shiro** 保护。
- 不引入 `edu.cinema:cinema-security`：成员2的 FilterChain 明确 `denyAll("/ticket-admin/**")`，两套鉴权不能叠加。
- 不改动订单、座位、支付逻辑（成员4）；不实现前端页面（成员1）。
- `/api/search/orders` 属于主业务 API（成员1/成员2的 JWT 体系），本服务只提供集群内部端点 `/internal/search/orders`。
- Elasticsearch 只做历史检索，**核销资格始终回 MySQL 主库核验**。

## 目录

```
member5/
├─ pom.xml                      # 父POM：Spring Boot 3.3.5 / Java 17
├─ checkin-service/             # 检票与搜索服务
│  ├─ pom.xml
│  └─ src/main/java/edu/cinema/...
│  └─ src/main/resources/       # application.yml / dev / db schema / ES mapping / logback
│  └─ src/test/java/edu/cinema/...
├─ docs/                        # TEAM-HANDOFF / INTEGRATION / API / TESTING / DEMO / REPORT
├─ monitoring/                  # prometheus.yml / grafana-checkin-dashboard.json
├─ scripts/                     # package.py / smoke.py
├─ evidence/                    # 仅放真实运行后生成的证据，见 evidence/README.md
└─ .gitignore
```

## 快速开始（dev / H2）

```bash
mvn clean verify
java -jar checkin-service/target/checkin-service-1.0.0.jar --spring.profiles.active=dev
```

默认端口：
- 业务/检票：`8082`
- 指标/健康：`18082`

dev profile 会自动创建 `checker01`（角色 `CHECKER`）和演示票券 `TKT-DEMO-0001`。密码只在 dev 配置里，不写入日志。

## 真实环境

1. 确认成员2已创建 `cinema_user` 表，并存在 `CHECKER` 或 `ADMIN` 账号。
2. 执行 `checkin-service/src/main/resources/db/schema.sql`（MySQL 8）创建成员5自有表。
3. 设置环境变量：`DB_URL`、`DB_USERNAME`、`DB_PASSWORD`、`ES_BASE_URL`、`JWT_SECRET` 不需要本模块（不要配置成员2的安全模块）。
4. 按 `docs/INTEGRATION.md` 与成员1/4对接 `/internal/search/orders` 与 RabbitMQ 事件。

## 重要说明

本包不包含伪造的运行截图或编造的性能数据。`evidence/` 只提供采集规范；所有 PASS 结论必须由本机真实执行 `mvn verify` 与 `scripts/smoke.py` 后生成。
