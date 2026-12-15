# my-skills

个人积累的跨项目 Agent Skill 仓库。

## 目录

- `skills/<name>/SKILL.md`：每个 skill 一个目录，含 `SKILL.md` 及可选 references/agents 等资源。

## 使用

### 本机全局使用（已配置）

本机 `C:\Users\differ\.agents\skills\` 下已为每个 skill 建立 Junction，指向本仓库 `skills\`，改仓库内容即生效。

```powershell
Get-ChildItem 'D:\Project\my-skills\skills' -Directory | ForEach-Object {
  $t = Join-Path 'C:\Users\differ\.agents\skills' $_.Name
  if (-not (Test-Path $t)) {
    New-Item -ItemType Junction -Path $t -Target $_.FullName
  }
}
```

### 单项目使用

把需要的 skill 目录复制（或 Junction）到项目的 `.agents/skills/` 下。

## 新增 skill

1. 在 `skills/` 下新建 `<name>/SKILL.md`（含 `name`、`description` frontmatter）。
2. 如需本机立即生效，补建 Junction（见上）。
3. 提交：`git add . && git commit -m "feat: add <name>"`。
