# 已迁入的后端

默认父pom保留cinema-schedule-service、cinema-coordinator、cinema-consumer-demo三个模块及其Boot3.2.9基线。

2026-11-29新增backend/member2（认证服务、cinema-security、cinema-observability）与backend/member5（独立Shiro checkin-service），保留其各自Boot3.3.5父POM。它们是成员交接的真实源码，不是空占位模块。外层-Pteam-handoff可把全部源码放入同一reactor验证，不改变任何应用的父POM或把安全链自动接到排期。

完整命令：`mvn -f backend/pom.xml -Pteam-handoff clean verify`；默认不带profile仍验证原三模块。详情与正式联调待办见[导入说明](../docs/member2-member5-import.md)。订单服务、前端及完整部署仍未迁入；正式JWT接排期、用户/票券/outbox合同、真实ES/MQ与网络认证待共同验收。
