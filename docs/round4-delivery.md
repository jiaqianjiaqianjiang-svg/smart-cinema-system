# 第四阶段交付记录（2026-11-28—2026-11-29）

2026-11-29最新状态：GitHub公开发布、三分支/基线标签、真实云端36项测试、匿名远程Clone构建及八服务运行验收均已完成，main保护已配置。新增证据位于evidence/round4/，文件名含github或20261129。下文保留11月28日检查点与失败修复记录，末尾为远程发布实测明细。

## 范围与当前状态

本轮迁移既有个人模块为公共Monorepo，未重写业务，未引入正式订单/认证/检票/前端。原个人工程位于相邻cinema-jjq目录，源码、私有.env和数据库均独立保留。

GitHub地址为 https://github.com/jiaqianjiaqianjiang-svg/smart-cinema-system ，个人账号jiaqianjiaqianjiang-svg，Public。2026-11-28本地交付时网页授权尚未完成，当时未创建或推送远程库、未执行Actions/远程Clone；2026-11-29所有者授权后已补齐，具体结果见后续追加的实际远程验收，未将本机测试冒充云端运行。

第三轮没有既有Git历史。本次在脱敏完整源码上诚实建立基线提交 `a7a0da956d1b63fdd26fa40eaff20d0fd8602ce7`，已创建本地附注标签 `v0.3.0-jjq`；该标签保持原三模块根布局。第二个提交迁移backend布局。当前准确SHA用 `git log -1 --format=%H` 获取，避免在提交内引用自身不存在的SHA。

## 实测结果

| 项目 | 实际结果 | 证据（docs/evidence/round4/） |
| --- | --- | --- |
| 原工程Java17 Maven clean verify | 36项，0失败/错误/跳过 | original-verify.log |
| backend聚合迁移后clean verify | 36项，0失败/错误/跳过 | monorepo-verify.log、junit-summary.json |
| 原工程文件保全 | 检查194项，0修改/缺失 | original-preservation.json |
| 新项目Compose构建/启动 | 独立项目名/端口/卷，实际成功 | compose-start.log、docker-smoke.json |
| MySQL稳定座位/场次/取消 | 真实MySQL＋HTTP订单Mock，PASS | acceptance-160347.json |
| 取消失败、Mock退款幂等、Leader补偿接管 | PASS，退款42.50元为模拟效果 | acceptance-160347.json |
| 双排期Nacos/共享MySQL/停机恢复 | 两实例实际调用、双向读写一致，PASS | nacos-160748.json |
| Sentinel Dashboard | 改规则后429，重启恢复5QPS，PASS | dashboard-160632.json |
| Sentinel熔断 | 正常→三次普通异常→阻断→探测成功→恢复，PASS | circuit-160636.json |
| ZooKeeper对账/幂等/故障 | 单Leader主动调用、正常退出/kill/断连/恢复，PASS | mock-160839.json |
| 宿主Java＋容器消费者 | 实际HTTP200及local-ide-demo响应头，PASS | hybrid-call.json |
| 恢复后readiness/公众API/消费者 | PASS，仅一个Leader | docker-smoke.json |
| 最终默认环境复核 | 八服务烟测PASS；initialize503、当前version开售409、mode NONE/CLOSED，公众404 | final-default-smoke.json、final-unconnected-guard.json |
| 公开前审计 | 文本/路径/暂存内容/完整已有历史通过 | publication-audit-prepush.json |
| 两套私有环境实际凭据排查 | 不回显值，暂存源码未包含 | two-environment-secret-check.json |
| 全部Git历史私网地址排查 | PASS；初扫描将脱敏程序CIDR常量误报，保留两次结果 | private-network-history-check.json、private-network-initial-findings.json |
| 独立本地Git Clone＋空Maven缓存 | 从依赖源下载、36项全部通过，新.env/空卷八服务启动烟测PASS | fresh-clone-verify.log、fresh-clone-junit.json、independent-clone-environment.json、independent-local-clone-smoke.json |
| GitHub Actions及远程Clone | 尚未执行，等待设备登录 | 后续追加，不以本地测试替代 |

实际环境：Windows、Java17、Maven3.9.11、Docker Desktop Linux容器；H2/Curator测试与真实MySQL分列，不混淆Mock与正式订单。新测试项目smart-cinema-round4，宿主端口统一+10000（排期18081、消费者18082、Nacos18848/19848、MySQL13306）。原项目cinema-jjq继续使用原端口和原卷。只读复核原库movie/hall/seat/showtime为20/22/254/32，未清空数据库。源文件哈希复核不能替代数据库备份恢复演练，本轮未执行灾难恢复。

命令：`mvn -f backend/pom.xml clean verify`；带独立.env的Compose三覆盖配置启动；`python scripts/round3_acceptance.py`；双实例覆盖启动后`round2_acceptance.py nacos`；显式governance-demo后`round2_acceptance.py circuit`；`round2_acceptance.py dashboard`及`mock`。具体参数与前提见development-guide、nacos、sentinel、zookeeper。混合模式使用run_local.py，再运行hybrid_acceptance.py；测试后停止宿主实验进程并恢复排期容器。所有故障测试保留原始失败历史，没有删除原23/36测试。

## 文件与结构变化

- 原三Java模块及父pom移到backend，包名/Java业务/测试断言保留；父Surefire显式测试时区Asia/Shanghai保证Windows/Linux一致。
- Dockerfile移到deploy/docker，初始化SQL移到database/init/01-schedule.sql，更新所有构建上下文/JAR/挂载路径；SQL语义未修改，没有对原库执行新迁移。
- application.yml仅增加Nacos注册IP/端口和Sentinel回调IP配置，支持容器访问宿主Java。
- .env.example/.gitignore/.gitattributes/.dockerignore、Actions、PR模板；scripts新增私有配置生成、端口映射、宿主启动、审计、证据脱敏、JUnit摘要、混合调用和烟测。验收脚本适配端口偏移，迁移脚本要求显式备份报告。
- 新增README、CONTRIBUTING、AGENTS、NOTICE及开发/部署/端口/排错/集成候选基线/群消息/本交付；既有架构、接口、数据库、三项技术与测试文档更新当前路径并保留历史。
- frontend和Kubernetes仅README职责预约，未加入不能编译的空模块。逐文件清单见本轮changed-files.txt；完整源码允许清单见source-manifest.json。

## 安全与权限

保留原始私有证据和备份，本公开副本替换个人路径/机器/邮箱/会话/私网IP；示例IP不可用于连接。两张截图目视检查安全，一张含私人地址截图未公开，文字JSON仍保留；哈希与说明见evidence/REDACTION.md和publication-redaction.json。所有已建历史都参与审计，.env、target、私有缓存/工具/IDE文件未进入版本库；不输出真实密码/令牌。不选择未经全组协商的项目许可证，未来成员代码需本人同意公开。

## 加入与后续工作

各成员把GitHub用户名交所有者，手动接受邀请，Clone后从integration创建本人feat分支，后端迁入backend、前端frontend，先检查依赖/契约/迁移编号，完成测试后commit/push并PR到integration。不共享账号/.env/数据库，不强推或自动合并他人代码。main保留稳定候选，联合验证后PR合并。

正式待集成：订单的事务冻结/初始化/取消/模拟退款/幂等及showtime_seat，认证管理/内部身份，票券归属核销，前端和全系统部署。全组还需确认共享库名/表账户权限、读写分离、服务名/端口、token方案、已核销异常处理，以及共享行锁或独立库持久冻结协议。当前不宣称跨服务并发一致性、全局集群限流或生产容量。

本机继续开发：在新公共目录检查git status→fetch→切feat/jjq-schedule→merge origin/integration→修改/测试/文档/审计→commit→普通push→PR。未授权完成远程前禁止伪造push/CI结果；原目录作为可恢复个人版本保留。

## 本地补充验收与保留的问题

独立Clone验收的源码为4e61756e0cc0ca4381ec787ed03a8ef795c389fe，来源是本机Git库，并非尚未建立的GitHub URL；空依赖缓存构建2分34秒，36项全部通过，0失败/错误/跳过。按README生成独立随机.env，启动新项目名和空MySQL/Nacos卷后烟测PASS；测试容器已停止，卷保留。主公共工作目录恢复默认八服务、订单unconnected、协调器dry-run/补偿关闭，独立Mock停止。远程克隆和CI仍必须在登录/发布后验证，不能用本地Clone代替。

公开新证据导出曾因Windows重复换行导致diff检查提示尾部回车，已修复导出器并对本轮公开副本规范LF、按实际文件字节重算摘要；原始证据和业务结论未变，记录export-newline-fix.json。历史私网地址初次检查误报sanitize_evidence.py内五个通用CIDR定义，保留初始发现，精确识别通用定义后其余全部历史无私人地址发现。

四个新增Docker状态JSONL的Windows转义路径在初次按纯文本脱敏时产生非法转义，已改为先解码JSON值再脱敏/重编码，从私有原始状态输出重新导出；全部证据JSON/JSONL解析复核通过，记录structured-redaction-fix.json。仅修复公开导出格式，未改测试状态与原始数据。

新增收尾临时验收曾误以为initialize503后仍为NOT_OPEN，实际既有reserve逻辑先关闭销售并预留版本，故为CLOSED，安全语义未改变。两次失败记录final-unconnected-guard-failed*.json保留；核对源码后单独检查新建NOT_OPEN、失败后CLOSED/NONE/initializedVersion=-1、使用最新version仍因未初始化返回409、公众404，全部通过。未改Java业务或原36项测试及断言来迎合此临时脚本。

最终源码清单与审计会在本地收尾提交更新；如尚未登录，下一步由所有者执行GitHub CLI网页设备登录（不发送密码或Token），之后继续建仓、普通推送三分支/标签、检查Actions、设置简单main保护、远程URL独立Clone复测。未手动邀请任何Collaborator。


## 2026-11-29远程发布与独立验证

- 所属个人账号jiaqianjiaqianjiang-svg（ID 286536549）；仓库 https://github.com/jiaqianjiaqianjiang-svg/smart-cinema-system ，API确认visibility=public/private=false，未创建Organization，原来同名仓库404，未覆盖任何仓库。
- 已普通推送main、integration、feat/jjq-schedule，基线附注标签v0.3.0-jjq指向a7a0da956d1b63fdd26fa40eaff20d0fd8602ce7。未强推，未邀请Collaborators；其余五条分支由成员接受所有者手动邀请后自行创建。
- 首次真实Actions运行：https://github.com/jiaqianjiaqianjiang-svg/smart-cinema-system/actions/runs/46227410922 。事件workflow_dispatch，head=f43adebd0a159612d3783629e458fdda6773b39a，GitHub托管ubuntu-24.04/Temurin17；下载实际Surefire artifact统计36项、失败0/错误0/跳过0。没有.env或本地依赖缓存。原始云端日志脱敏副本github-actions-46227410922.log、统计github-actions-junit-46227410922.json均保留。
- 最初两次push未出现自动运行记录，未将其解释为成功；新增手动入口并实际运行以上CI。后续push/PR触发情况将在后续证据追加；不猜测原因、不用手动触发冒充push事件。
- CI成功后通过GitHub API配置main保护：PR；required context=Java 17 / Maven verify（GitHub Actions app 15368）；禁止force push/分支删除；解决会话；审批人数0，不强制管理员与最新基线，以便小组正常合并。完整回执main-protection-response-20261129.json保留。后续开发仍须PR/测试，不以所有者权限绕过正常流程。
- 以credential.helper为空、GIT_TERMINAL_PROMPT=0匿名从真正GitHub URL Clone到全新目录，source=0e04c1dc07dee462fb2f92e3b8dd8ccc4639fee2。按README构建，36项全部通过，总用时1分06秒；本地复用了11月28日从空目录下载的课程缓存以节省重复下载，独立云端CI另行证实无需该缓存。GitHubClone未复制原.env，setup_env生成新随机密码，独立项目smart-cinema-github-clone-20261129/端口+20000/空MySQL与Nacos卷。
- 远程Clone的八服务全healthy；排期/消费者/双协调器readiness、电影/影院/场次查询、Nacos真实消费者HTTP及唯一Leader烟测PASS。证据github-remote-clone-acceptance-20261129.json、github-remote-clone-smoke-20261129.json、github-clone-containers-20261129.json、github-clone-verify-20261129.log。
- 运行验证后停止远程Clone容器（保留卷），恢复公共工作目录默认八服务；原cinema-jjq环境和数据库未用于远程Clone测试。新目录本机私有.env仍为smart-cinema-round4、端口+10000，其他组员按README默认端口/本人独立.env运行，不复制本机配置。
- 当前main仍是已验证个人模块的初始集成，其他五人业务尚未迁入；订单事务/锁/退款幂等、正式认证、票券检票、前端与Kubernetes待各负责人完成。API/表归属、主库协同冻结或独立库协议等待确认事项保持不变。

本阶段没有部署公共业务服务器或完整售票系统。最终分支/SHA以git log及远程分支为准，当前个人分支feat/jjq-schedule；后续以已完成的任务提交和PR同步，不提交每次临时修改。


### 自动触发观测与初始PR

当前个人提交84743b0f03a37232b99164f74bf9dad6bb407919再次实际通过云端CI：https://github.com/jiaqianjiaqianjiang-svg/smart-cinema-system/actions/runs/46228066049 。个人发布PR为 https://github.com/jiaqianjiaqianjiang-svg/smart-cinema-system/pull/1 ，仅包含本人协作配置、文档及证据，已检查无Java业务/测试删除和其他成员代码。初始导入按PR进入integration，再PR到main，不直接强推或绕过保护。

已核对YAML的push(main/integration/feat/**)及pull_request(main/integration)配置、Actions启用/工作流active；当前环境中多次push和PR创建仍未出现自动事件。包括使用本人OAuth Git凭据的推送也未观察到自动运行，原因尚未确定。以上两次success均为workflow_dispatch，不宣称自动push/PR触发已实测成功。这是本轮保留的问题；后续在GitHub界面排查账号/事件限制，期间用手动入口核对同SHA并保留真实结果，不能把无run视为通过。未引入额外服务器/Webhook/Jenkins来掩盖限制，也未放宽Java测试或必需检查。

公开范围、历史审计、分支保护、远程Clone和两种运行模式已有真实证据。正常成员加入步骤与六条分支映射见CONTRIBUTING/AGENTS；完整群消息见group-chat-message.md。最新分支/SHA以GitHub和git rev-parse HEAD为准，观察快照github-publication-observation-20261129.json只是采集时刻，不冒充后续合并后的最新SHA。


### main保护最终配置与平台关联问题

integration提交c469c084dbc70492cf9403f251890fa09ab44255的真实CI运行46228370703成功，REST CheckRun显示GitHub Actions app15368及Java 17 / Maven verify成功；但PR #2的GraphQL statusCheckRollup仍为空，gh pr checks显示no checks，正常合并被分支策略拒绝。未使用--admin、未强推、未发布人工伪造的passing status。

按任务明确要求“不要设置导致所有成员均无法正常合并的复杂保护规则”，最终保留main的PR、禁止force push/删除、会话解决，审批人数0、管理员不强制；暂缓required_status_checks（null），待自动push/PR事件及检查关联修复后再启用。原先尝试配置必需检查的回执保留为历史，最终设置见main-protection-final-20261129.json，问题证据见pr-ci-association-issue-20261129.json。Java业务、原36项测试/断言和实际CI执行要求没有删减；当前每次PR由提交者手动运行同SHA的CI并审核真实结果。

因此本轮已完成公开仓库、源码/标签/分支、协作规范、云端与远程Clone真实验收；尚未实测成功的是自动push/PR触发及其必需检查关联。不能把这两项标记为已完成，不用本地测试或手动事件代替其结论。
