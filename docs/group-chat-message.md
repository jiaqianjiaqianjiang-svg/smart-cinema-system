# 小组微信群消息

2026-11-29仓库已公开发布，可复制下文发送。当前仅集成排期与服务治理，完整小组模块待迁入。本工具不会代发消息。

大家把自己的GitHub用户名发给我，我会邀请加入公共仓库：
https://github.com/jiaqianjiaqianjiang-svg/smart-cinema-system

接受邀请后git clone上面的地址，git switch integration，再从integration建自己的分支：蒋佳倩feat/jjq-schedule；吕美玲feat/lml-frontend；卢钰钰feat/lyy-auth；代光金feat/dgj-order；李佳颖feat/ljy-ticket；林航宇feat/lhy-deploy。

后端工程放backend，前端放frontend，部署放deploy。现在只有排期与服务治理完成集成，Mock订单仅实验，大家的正式模块还没迁入。每人按README生成本机.env，独立数据库和容器，不提交密码、target、缓存或IDE配置。迁入本人代码前请确认同意公开。

修改后先测试，git add具体文件、git commit、git push本人分支，然后发PR到integration；联合验收后再合main，不强推覆盖别人。新手详细步骤看CONTRIBUTING.md；API看docs/integration-contract.md，数据库看database-design.md/database-migration.md，版本/归属看group-integration-baseline.md，运行调试看development-guide.md。公共接口、pom依赖、迁移编号或Compose冲突先在组里确认，不自行重写公共配置。
