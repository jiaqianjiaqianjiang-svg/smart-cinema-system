> 原成员交接文档，保留原始业务约定。当前公共仓库的导入路径、产物排除和实际验收以 [统一导入说明](../../../docs/member2-member5-import.md) 为准。

# 给组员的同步说明

以下文字可以直接复制到小组群；这里仅准备交付材料，没有自动向任何人发送消息。

> 成员 2 已交付认证/测试/日志代码，入口 README.md。技术栈 Java17 + Boot3.3.5。公共依赖 cinema-security:1.0.0 负责主业务 JWT/角色鉴权，cinema-observability:1.0.0 可独立给 Shiro 检票服务用。登录 POST /api/auth/login，后续携带 Authorization: Bearer token。请共同确认 docs/API.md 的路径、角色、订单响应字段与数据库 cinema_user 字段。各自接入后再做全组业务回归；本包真实执行范围见 evidence，不代表 Redis/MQ/Shiro 已验收。

| 成员 | 需要同步/接入的内容 | 联调验收 |
| --- | --- | --- |
| 1 前端 | 登录请求 username/password；使用 accessToken；调用 /api/auth/me；处理 401/403；订单 Idempotency-Key；展示响应 traceId 便于排错 | viewer 登录、ADMIN 统计页、越权提示；不要让前端 role/userId 成为后端信任来源 |
| 3 治理 | 排期主业务接 cinema-security；公开读取和 ADMIN 维护接口按 API.md；RestClient trace 透传；新增 URL 同步安全清单 | Nacos/Sentinel 和安全链同时工作；新增接口未误开放 |
| 4 订单 | 安全 starter + 相同 JWT 配置；创建从 CurrentUser 取身份；查询 owner/admin；支付取消 owner；真实主库条件更新；订单响应 orderNo/status | 执行 ExternalBusinessTest；另做 200 并发/10 座位、MQ 幂等、真实超时竞争和数据库核对 |
| 5 检票搜索 | 独立 Shiro 服务仅接 observability；约定共享账号表/角色 CHECKER；服务自行认证。历史搜索按身份限制数据范围；traceId/orderId 跟随事件 | 未授权检票拒绝；并发重复核销仅成功一次；ES 不是检票事实源 |
| 6 集成部署 | 复制源码模块或发布本地 Maven；建 cinema_user；容器注入 DB/JWT/CORS 配置；同步密钥/时钟；stdout 日志收集 | 认证与订单多副本共享 MySQL/JWT 配置；health 探针、前端路由与独立监控网络 |

## 待全组确认的契约

1. 当前仓库只有设计 Word，无既有实现。请以全组统一版本确认 Boot、数据库表名、JSON 是否统一 data 包装；若调整须一起更新测试。
2. ADMIN 仅管理/查看，不默认具有 USER 支付权限；CHECKER 的登录属于独立 Shiro 应用。
3. 注册默认 USER；演示账号和内存数据库仅 dev。生产模式不会自动初始化账号。
4. 订单顶层 orderNo/status、创建 showtimeId/seatId、冲突 409，见 API.md。真实集成测试会消耗可售座位，必须使用测试数据。
5. 当前认证是短期 JWT，无刷新/即时吊销机制；如课程要求停用立即生效，应另约定服务端 tokenVersion/黑名单并补测试。

## 建议合并顺序

成员 6 建全组分支 → 合并公共模块和认证服务 → 成员 1 验证登录 → 成员 3/4 接主业务鉴权与归属检查 → 成员 5 接日志并保持 Shiro 独立 → 配置真实业务环境运行外部测试 → 保存实际截图、测试报告与数据库核对记录。
