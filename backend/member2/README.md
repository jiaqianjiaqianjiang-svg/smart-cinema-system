> 公共仓库导入说明（2026-11-29）：本目录保留成员交接源码及原父POM（Boot 3.3.5），下文是原交接说明。bin/JAR、Office和原始日志仍在本机原压缩包，不随公共源码发布；涉及这些产物的历史说明不可直接照搬。当前构建命令、建议端口和新旧测试证据见 [统一导入说明](../../docs/member2-member5-import.md)。尚未接入排期的正式鉴权或全组订单/检票链路。

# 成员 2：认证、测试与日志

对应原方案成员 2 的 **Spring Security / JUnit / Logback**，Java 17、Spring Boot 3.3.5、Maven 3.9+。本目录是可独立构建的交付单元，不包含其他成员的 Redis、RabbitMQ、排期和 Shiro 业务实现。

## 先运行

```powershell
mvn clean verify
java -jar auth-service/target/auth-service-1.0.0.jar --spring.profiles.active=dev
```

无 Maven 时，分发包中的 `bin/auth-service-1.0.0.jar` 可直接用第二条命令启动（替换路径为 `bin/…`）。开发服务监听 8081，`GET /actuator/health` 检查健康状态。

dev 账号：`viewer`、`otheruser`（USER），`admin`（ADMIN），密码均为 `CinemaDemo123!`。这些账号仅在显式启用 dev profile 时创建，H2 内存数据重启即消失。集成环境使用 MySQL、独立随机密钥，不启用 dev。

```powershell
$body = @{username='viewer'; password='CinemaDemo123!'} | ConvertTo-Json
$login = Invoke-RestMethod -Uri http://localhost:8081/api/auth/login -Method Post -ContentType application/json -Body $body
Invoke-RestMethod -Uri http://localhost:8081/api/auth/me -Headers @{Authorization="Bearer $($login.accessToken)"}
```

## 交付内容

| 目录 | 用途 |
| --- | --- |
| cinema-security | 主业务应用引入的角色鉴权、JWT 验证和 CurrentUser 工具 |
| cinema-observability | 可单独给 Shiro 服务引入的 trace/MDC/Logback 公共模块 |
| auth-service | 注册、登录、当前身份、JDBC 账号存储、开发演示账号 |
| auth-service/src/test | 认证/授权/日志测试；显式标注的订单夹具；可选真实订单联调测试 |
| docs | 接口约定、按成员联调说明、个人报告、演示与验收清单 |
| scripts | 冒烟验证与交付打包脚本 |
| evidence | 实际构建、运行记录与测试报告；以最终文件为准 |

先读 [组员同步说明](docs/TEAM-HANDOFF.md)，再按 [集成指南](docs/INTEGRATION.md) 合并。接口见 [API](docs/API.md)，本人报告见 [个人任务报告](docs/MEMBER2-REPORT.md)。

已生成的可编辑材料：[个人 Word 报告（原交接产物说明）](../../docs/member2-member5-import.md#原始交接产物与证据)、[组员同步 Word（原交接产物说明）](../../docs/member2-member5-import.md#原始交接产物与证据)、[7 页个人答辩 PPT（原交接产物说明）](../../docs/member2-member5-import.md#原始交接产物与证据)。[真实测试报告（原交接产物说明）](../../docs/member2-member5-import.md#原始交接产物与证据)可直接用浏览器打开。

分发包还包括 `bin/` 下的可执行服务 JAR 与两个公共模块 JAR，源码目录中的 `target/` 不随包传送。重新打包前运行测试与冒烟，再执行 `python scripts/package.py`；加 `--documents` 可再生成 Word/PPT（需要 python-docx/python-pptx）。压缩包 SHA-256 校验值在同名 `.zip.sha256` 文件，每个包内文件的哈希在 `SHA256SUMS.txt`。

## 重要边界

公共安全模块必须装到实际处理订单的应用；仅让网关验 JWT 而后端信任 `X-User-Id` 不安全。URL 角色校验不能替代订单归属校验，组员 4 必须在服务层查主库后调用 `CurrentUser.requireOwner*`。

本地 JUnit 的订单状态测试使用内存夹具，只验证鉴权连接方式和状态契约。真实 Redis/MySQL/RabbitMQ 的防超卖、支付/超时竞争，以及 Shiro 重复核销，需要全组集成后执行，不能用本地测试报告替代。可选 `ExternalBusinessTest` 未配置真实服务时会跳过，详见测试说明。
