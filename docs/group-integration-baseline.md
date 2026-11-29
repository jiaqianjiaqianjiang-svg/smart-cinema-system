# 小组集成候选基线

2026-11-28整理自实际第三轮代码；第四阶段只迁移工程及协作工具。版本见versions.md；Spring Security/Shiro等依赖在其他成员迁入后真实构建确认。

| 服务/责任 | 当前状态 | 数据职责 |
| --- | --- | --- |
| cinema-schedule-service / 蒋佳倩 | 实现并有MySQL验收 | movie、cinema、hall、seat、showtime、操作进度 |
| cinema-consumer-demo / 蒋佳倩 | 治理实验 | 无订单数据 |
| cinema-coordinator / 蒋佳倩 | Leader对账/取消补偿，HTTP Mock实验 | 不直接修改订单/退款表 |
| cinema-order-service / 代光金 | 名称候选，待迁入 | orders、showtime_seat、退款、消息 |
| cinema-auth-service / 卢钰钰 | 源码已导入backend/member2，独立演示，正式接入待验 | 用户、权限、正式管理认证 |
| cinema-checkin-service / 李佳颖 | 源码已导入backend/member5，原ticket-service为候选名，正式联调待验 | 票券/核销归属需共同确认 |
| 前端 / 吕美玲 | 待迁入 | 正式API调用 |
| 部署 / 林航宇 | 目前只有个人Compose | K8s、统一网络/健康检查 |

Nacos负责服务发现，ZooKeeper只做任务Leader协调。HTTP Mock验证不能替代真实订单事务/幂等及跨服务一致性验收。完整DTO/错误码/示例见integration-contract.md。

候选共享MySQL主库，按表职责管理；当前库cinema_schedule只有个人表。读写分离、公共库名/账户权限、票券归属、认证令牌和异常已核销订单处理需全组确认。共享主库时订单创建/冻结协同场次行锁；独立库采用持久冻结协议与补偿，version本身不保证一致性。

空库按01-schedule.sql→V3→V4初始化；旧库备份预检后手动V3→V4，保留执行记录。V3/V4已占用；新编号先登记评审，不得两人共用，不在启动时执行破坏迁移。禁止改别人表或清空数据库。每人独立.env/项目名/卷，integration与main另设环境，尚未建立公共服务器。

正式订单需实现initialize/freeze/cancel/unfreeze/reconcile，持久化operationId摘要及结果，取消/退款/票券作废保证事务；排期提供内部场次、物理座位及补偿接口。正式适配后须共同验证合同、并发、失败恢复，不把模拟结果标为集成完成。

2026-11-29导入记录见[member2-member5-import.md](member2-member5-import.md)。保留双Boot父POM与原排期基线；不把源码构建成功说成用户身份/订单/票券/核销的正式闭环已完成。
