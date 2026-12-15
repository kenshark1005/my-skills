# my-skills

个人积累的跨项目 Agent Skill 仓库。

## 目录

- `skills/<name>/SKILL.md`：每个 skill 一个目录，含 `SKILL.md` 及可选 references/agents 等资源。

当前 skills：

- `ai-learning-workflow`：AI 学习/编程任务的规划、AI-first 实施、验收、闭卷复现、面试表达与每周复盘。用法见 `skills/ai-learning-workflow/USAGE.md`。
- `reframe`：为正在构建的东西寻找更准确的专家词汇。
- `in-your-own-words`：用自己的话复述用户目标。
- `bro`：把最后一条消息说得更简单。

## 安装

### 通过 npx skills 安装（推荐）

```bash
# 查看仓库内可安装的 skill
npx skills add kenshark1005/my-skills --list

# 项目级：装到当前项目的 .agents/skills/，并生成 skills-lock.json
npx skills add kenshark1005/my-skills --skill "*" -y

# 用户级：装到 ~/.agents/skills/，全局可用
npx skills add kenshark1005/my-skills --skill "*" -g -y

# 只装单个 skill
npx skills add kenshark1005/my-skills --skill reframe -y

# 更新已安装的 skill
npx skills update
```

> 若克隆 GitHub 时遇到 `schannel: failed to receive handshake`，重试即可。

### 本机全局使用（Junction 方式）

本机 `C:\Users\differ\.agents\skills\` 下已为每个 skill 建立 Junction，指向本仓库 `skills\`，改仓库内容即生效。

```powershell
Get-ChildItem 'D:\gank\Projects\my-skills\skills' -Directory | ForEach-Object {
  $t = Join-Path 'C:\Users\differ\.agents\skills' $_.Name
  if (-not (Test-Path $t)) {
    New-Item -ItemType Junction -Path $t -Target $_.FullName
  }
}
```

> 用 npx skills `-g` 安装前，先删除对应 Junction，避免同名冲突。

### 单项目使用

把需要的 skill 目录复制（或 Junction）到项目的 `.agents/skills/` 下，或用上面的 npx skills 项目级安装。

## 新增 skill

1. 在 `skills/` 下新建 `<name>/SKILL.md`（含 `name`、`description` frontmatter）。
2. 如需本机立即生效，补建 Junction（见上）。
3. 提交：`git add . && git commit -m "feat: add <name>"`。

## 版本管理

- 每个 skill 可在自己的目录维护 `CHANGELOG.md`。
- 每次发布给 skill 打 tag：`<skill-name>-vX.Y.Z`，例如 `ai-learning-workflow-v0.1.0`。
- 已发布的 tag 不要重写；新版本新建 tag。
- 推送到远程：`git push` 与 `git push --tags`。
