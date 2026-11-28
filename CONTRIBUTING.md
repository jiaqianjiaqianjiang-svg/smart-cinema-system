# 从Clone到Pull Request

仓库：https://github.com/jiaqianjiaqianjiang-svg/smart-cinema-system 。把GitHub用户名发给所有者，由其手动邀请并接受Collaborator邀请；不共享账号或Token。

## 首次准备

安装官方Git（https://git-scm.com/downloads）、Java17、Maven3.9.x、Docker Desktop。可选GitHub CLI（https://cli.github.com/），运行 `gh auth login --web --git-protocol https` 后在网页授权。

```powershell
git clone https://github.com/jiaqianjiaqianjiang-svg/smart-cinema-system.git
cd smart-cinema-system
git config user.name "你的GitHub用户名"
# 从GitHub Settings/Emails复制本人noreply邮箱
git config user.email "你的GitHub-noreply邮箱"
git fetch origin
git switch integration
git pull --ff-only origin integration
git switch -c feat/dgj-order
```

换成AGENTS.md里本人分支。已有本地分支用git switch；远程已有用 `git switch --track origin/分支名`。main是稳定/答辩版本，integration联合调试，当前只集成个人初始模块。

## 迁入自己的已有工程

后端放backend，前端放frontend；先取得本人同意公开，核对技术版本/接口/端口/迁移编号。只把真实可编译模块加入backend/pom.xml，不复制target、依赖缓存或IDE私有配置。模块名先核查本人已有代码，不覆盖其他成员pom/API。

## 日常修改

```powershell
git status
git fetch origin
git switch feat/dgj-order
git merge origin/integration
# 修改、调试
mvn -f backend/pom.xml clean verify
python scripts/publication_audit.py --history
git diff
git add 具体文件路径
git diff --cached
git commit -m "feat(order): explain the completed change"
git push -u origin feat/dgj-order
gh pr create --base integration --head feat/dgj-order
```

提交说明写修改、原因、测试、影响与未验证事项。PR注明接口/迁移变化、Mock与正式区分、公开权限确认；Actions真实成功才算CI通过。相对完整任务作为提交单位，不提交每个临时编辑。

## 冲突、同步与公开

merge前提交本人修改或明确stash；不要用reset --hard/强推处理冲突。git status定位文件，阅读双方代码和冲突标记，保留业务含义，拿不准公共接口/数据结构就找负责人。解决后git add、commit、测试、普通push；需要取消合并时先确认本人修改已保存，再git merge --abort。

本人分支持续fetch/merge origin/integration。main禁止force push和直接删除，优先PR；不自动合并别人的修改。迁移编号由集成负责人分配，Security/Shiro/框架冲突先协商，不直接升级全组依赖。

source_manifest生成源码清单，publication_audit检查暂存/历史。敏感原始证据留项目外，sanitize_evidence生成脱敏副本；保留失败结果，截图人工核对。默认不打包ZIP，不提交.env、target、工具或私人数据库。
