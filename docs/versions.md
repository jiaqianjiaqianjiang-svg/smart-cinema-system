# 固定版本与依据（2026-11-24）

| 组件 | 版本 | 依据 |
| --- | --- | --- |
| Java | 17 | [Spring Cloud Alibaba 2023.x 要求 JDK 17+](https://github.com/alibaba/spring-cloud-alibaba) |
| Spring Boot | 3.2.9 | [Spring Cloud Alibaba 2023.x 对应 Boot 3.2.x](https://github.com/alibaba/spring-cloud-alibaba) |
| Spring Cloud | 2023.0.3 | [Spring Cloud 2023.0 发行说明](https://github.com/spring-cloud/spring-cloud-release/wiki/Spring-Cloud-2023.0-Release-Notes) |
| Spring Cloud Alibaba | 2023.0.3.4 | [官方发行页](https://github.com/alibaba/spring-cloud-alibaba/releases)；BOM 锁定 Nacos 客户端 2.4.3、Sentinel 1.8.8 |
| Nacos 服务端 | 2.4.3 | 与 BOM 中客户端同主版本；[官方历史版本](https://nacos.io/download/release-history/) |
| Sentinel Dashboard | 1.8.8 | 与 BOM 中客户端一致；[官方发行页](https://github.com/alibaba/Sentinel/releases) |
| Springdoc OpenAPI | 2.5.0 | [官方矩阵：Boot 3.2.x 对应 2.3.x 至 2.5.x](https://springdoc.org/v2/) |
| Curator | 5.7.1 | [Apache LeaderLatch 说明](https://curator.apache.org/docs/recipes-leader-latch/) |
| MySQL 容器 | 8.4.13 | [MySQL 官方镜像标签](https://hub.docker.com/_/mysql/) |
| ZooKeeper 容器 | 3.9.7-jre-17 | [ZooKeeper 官方镜像标签](https://hub.docker.com/_/zookeeper/tags) |

本机下载的 Temurin JDK 17.0.20.1+1、Maven 3.9.11 和 Nacos 2.4.3 都经过各自官方校验文件核验。`_local_tools/` 不属于提交材料。
