# 排错入口

| 现象 | 检查 |
| --- | --- |
| Java/Maven版本错误 | java -version、mvn -version，IDE Maven Runner选17 |
| Docker不可用 | Docker Desktop启动、Linux容器、WSL2、新终端PATH |
| 端口冲突 | 只停本人项目应用，用独立项目名和端口偏移 |
| MySQL连接失败 | mysql是否healthy；本机用localhost，容器用mysql；不输出密码 |
| Nacos注册但不可达 | 注册地址不能给容器127.0.0.1，核对宿主可达IP、映射、防火墙 |
| Nacos客户端失败 | HTTP/gRPC宿主端口差1000，容器仍8848/9848 |
| Sentinel无实例 | 先请求资源、等心跳，核对回调IP和8719可达 |
| 查询429 | 5QPS生效，按隔离实验查看规则 |
| 新场次公众404 | NOT_OPEN或未初始化，不是假丢数据；管理员仍可查 |
| 取消/下架202 | 查询operationId进度，不当退款成功 |
| MANUAL_REVIEW | 订单异常，找负责人核对，不擅自修改订单/券 |
| 迁移checksum不一致 | 不改已应用SQL，分配新版本，不删库重跑 |
| Git dubious ownership | 仅信任本人确认的具体仓库目录，不加safe.directory通配符 |
| push被拒绝 | fetch、merge、测试再普通push，不强推 |
| CI失败 | 看实际Surefire/Actions，保留失败，不删测试 |

数据库恢复、删除卷、公共API修改前先确认影响和备份。历史Nacos单节点peer恢复不能直接套用生产多节点。
# GitHub CI未出现运行记录

推送后先查看Actions，确认事件、分支、head SHA及结论；没有记录不能视为测试成功。Backend CI保留workflow_dispatch入口，可在Actions选择分支手动Run workflow，或用 `gh workflow run backend-ci.yml --ref 本人分支`。必须记录手动触发方式和实际SHA，不用本机PASS替代云端结果；后续PR/推送也要检查真实运行。目前main要求PR、禁止强推/删除，审批人数0；CI手动运行成功但未关联PR，暂缓必需状态门禁。修复自动事件及PR关联后，再启用Java 17 / Maven verify必需检查；不提交虚假的passing status。
