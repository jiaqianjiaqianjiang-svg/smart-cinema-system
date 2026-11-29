> 原成员交接文档，保留原始业务约定。当前公共仓库的导入路径、产物排除和实际验收以 [统一导入说明](../../../docs/member2-member5-import.md) 为准。

# 合并和部署指南

## 安装依赖

在本目录执行 `mvn clean install`，将父 POM 和两个公共模块安装到本机 Maven 仓库。其他成员源码引用同版本 `edu.cinema:*:1.0.0`；更方便的方案是把三个子模块加入全组 Maven reactor。仅复制 JAR 到目录不能自动建立 Maven 依赖。

主业务应用添加：

```xml
<dependency>
  <groupId>edu.cinema</groupId><artifactId>cinema-security</artifactId><version>1.0.0</version>
</dependency>
```

已包含 Web、Validation、Security、OAuth2 Resource Server、日志公共模块。Boot 自动装配导入，无需扩大 `@ComponentScan`。移除主业务应用原来的默认 SecurityFilterChain，避免重复链；若已有复杂安全配置，应人工合并规则，不能直接叠加。未知路径默认拒绝，新增接口请扩展 allowlist。

Spring Boot **3.x / Jakarta / Java 17** 与本交付兼容；Boot 2 的 javax 项目不能直接混用。依赖默认 Logback，避免再引入互相冲突的日志实现。成员 3 使用 Spring Cloud Alibaba 时需选择与全组 Boot 版本匹配的 BOM，未经集成不能宣称兼容。

## MySQL 与身份表

原方案字段为示意 `user / role`。本模块为避免 `user` 关键字，使用 `cinema_user` 单表和 `role_code`，每账号单角色；字段 `id/username/password_hash/role_code/enabled`。若全组已有表，修改 `UserRepository` SQL/映射；不要另建不一致账号体系。

MySQL 8 在主库执行 `auth-service/src/main/resources/db/schema.sql`。应用集成环境默认不自动建表。密码只能存 BCrypt 哈希；管理账号由受控 SQL/管理流程创建，不开放 ADMIN 注册入口。可在 dev 下查看哈希进行教学，但不要把真实密码提交。

```powershell
$env:DB_URL='jdbc:mysql://127.0.0.1:3306/cinema?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Shanghai'
$env:DB_USERNAME='cinema'
$env:DB_PASSWORD='<本地数据库密码>'
# 首次生成一个随机 secret，安全保存并同步到每个主业务实例；不要每次启动重新生成。
$bytes = New-Object byte[] 48
[System.Security.Cryptography.RandomNumberGenerator]::Fill($bytes)
$env:JWT_SECRET=[Convert]::ToBase64String($bytes)
$env:JWT_ISSUER='cinema-auth'
$env:JWT_AUDIENCE='cinema-main-api'
java -jar auth-service/target/auth-service-1.0.0.jar
```

上面的随机数 API 适用于 PowerShell 7；Windows PowerShell 5.1 可用 `[System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)`。JWT_SECRET 按 UTF-8 文本作为 HMAC 密钥使用（不再 Base64 解码），至少 32 字符；部署实际使用随机值。HMAC 验签者也能签发令牌，仅给可信主业务服务共享；需要更强隔离时后续改为非对称密钥。

在订单/排期应用配置相同 `cinema.security.jwt-secret/issuer/audience/token-ttl-seconds`，以及精确前端来源 `allowed-origins`。环境变量映射可复用 auth-service/application.yml 中 `cinema.security` 段，或使用 Boot 标准变量 `CINEMA_SECURITY_JWT_SECRET` 等。不要误以为只设置 `JWT_SECRET` 就会自动映射到没有此 YAML 的项目。

## 订单归属检查（成员 4 必须接入）

```java
// 创建：不能接收客户端 userId 作为身份。
long userId = CurrentUser.id();
// 查询：先按 orderNo 从主库加载 order，再检查实际归属。
CurrentUser.requireOwnerOrAdmin(order.getUserId());
// 支付/取消：仅本人，之后仍需数据库 WHERE status='PENDING' 条件更新。
CurrentUser.requireOwner(order.getUserId());
```

在事务服务层使用，不要仅由前端隐藏按钮。所有者校验、状态转换和金额校验都不能因引入安全 starter 而省略。搜索服务 USER 必须强制 userId 过滤，管理员范围由组内统一策略限定。

## 日志接入（所有服务）

主业务自动包含日志模块；独立 Shiro 应用**只**引入 `cinema-observability`，不引入 `cinema-security`，避免两套鉴权链。每个应用配置：

```yaml
spring:
  application:
    name: cinema-order-service  # 每个服务不同
logging:
  config: classpath:cinema-logback.xml
```

每条日志包含时间、级别、服务、traceId、orderId、logger，输出到容器 stdout。HTTP filter 在安全链之前运行，401/403 同样带 trace。默认不记录 URL、query、请求体、Authorization、密码、完整 token。关键事件显式记录用户 ID、订单 ID、状态、处理结果；业务确认真实订单后设置：

```java
try (var scope = org.slf4j.MDC.putCloseable("orderId", order.getOrderNo())) {
    log.info("order_paid userId={} state=PAID", CurrentUser.id());
}
```

局部 MDC scope 会在退出时清除 orderId，因此业务日志可关联订单，外层 HTTP 汇总日志不一定含 orderId。请求汇总保证 traceId；业务日志保证 orderId。不要将客户端 X-Order-Id 当真实业务身份。

通过 Boot 注入的 `RestClient.Builder` 发起调用，会自动透传 X-Trace-Id；手工 `RestClient.create()`、Feign 和异步线程需自行透传。RabbitMQ event header 中带 traceId，消费者在 `try/finally` 中设置/清理 MDC；不要跨线程直接依赖 ThreadLocal。异常堆栈应来自已脱敏的异常，避免第三方异常 message 带敏感数据。

## Nginx、容器与监控

前端 `/api/auth/**` 转发认证服务 8081，其他 `/api/**` 按业务路由到实际服务；透传 Authorization、Idempotency-Key、X-Trace-Id。不要把所有 `/api/**` 都转到认证服务，订单生产接口不在认证服务中。给前端暴露 X-Trace-Id 响应头。跨域白名单配置浏览器 origin（协议+主机+端口）。

服务使用无状态 JWT，多副本无需黏性会话；认证账号数据库必须共享，不能使用每 Pod 独立 H2。健康检查路径 `/actuator/health`；可进一步使用 `/actuator/health/liveness`、`readiness`（Boot 环境开启 probes）。本包未开放 Prometheus，成员 5/6 应在隔离管理端口设置监控安全链和网络限制。不要为能抓取指标而将整个 actuator 公开。
