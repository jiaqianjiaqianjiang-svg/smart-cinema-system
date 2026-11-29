# 端口、服务名与归属

| 服务 | 默认宿主端口 | 当前状态 |
| --- | --- | --- |
| 前端/Nginx | 80 | 建议，未集成 |
| 排期/消费者 | 8081/8082 | 已实现 |
| 协调器A/B、排期副本 | 8083/8084/8085 | 已实现；副本可选 |
| 独立订单Mock | 8090 | 仅实验，非正式订单 |
| 订单/认证/检票 | 8091/8092/8093 | 订单未导入；认证与检票源码已导入，演示建议覆盖为8092/8093 |
| 检票管理/指标 | 18093 | 建议覆盖；成员原默认18082与现有开发环境冲突 |
| MySQL | 3306 | 已实现 |
| Nacos HTTP/gRPC | 8848/9848 | 已实现，宿主映射保持+1000 |
| Sentinel/ZooKeeper | 8858/2181 | 已实现 |
| Redis | 6379 | 规划 |
| RabbitMQ/管理台 | 5672/15672 | 规划 |
| Elasticsearch/Prometheus | 9200/9090 | 规划 |

默认绑定127.0.0.1。容器之间使用DNS+内部端口；排期副本内部仍8081，协调器内部8083/8084。宿主偏移只改变映射，不改变Docker内部地址。

服务名：cinema-schedule-service、cinema-order-service、cinema-auth-service、cinema-ticket-service、cinema-coordinator、cinema-consumer-demo；订单/认证/检票是候选名，正式模块迁入时核对统一。真实业务注册发现统一Nacos，ZooKeeper只做协调，不另建注册机制。
