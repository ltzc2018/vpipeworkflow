# Git 双通道推送技能

## 用途

为本项目安全地检查、提交和推送 Git 变更。支持两种已验证的 GitHub 推送方式：

1. SSH：`git@github.com:ltzc2018/vpipeworkflow.git`
2. HTTPS：`https://github.com/ltzc2018/vpipeworkflow.git`，由 `gh auth git-credential` 提供凭据

本项目实际仓库路径为：

```text
/Users/minichen/WorkBuddy/2026-11-12-21-10-11/.vpipeworkflow-t
```

## 推送前检查

```bash
repo="/Users/minichen/WorkBuddy/2026-11-12-21-10-11/.vpipeworkflow-t"
git -C "$repo" status --short --branch
git -C "$repo" branch --show-current
git -C "$repo" log -5 --oneline --decorate
git -C "$repo" remote -v
git -C "$repo" lfs status
git -C "$repo" fetch origin
git -C "$repo" rev-list --left-right --count HEAD...origin/main
```

`0 0` 表示本地与远程同步；有未提交变更或远程领先时，不要直接覆盖远程历史。

## SSH 推送

适用于本机 SSH 密钥已配置、且 `git ls-remote origin` 能成功的情况：

```bash
git -C "$repo" ls-remote --heads origin main
git -C "$repo" remote get-url --push origin
git -C "$repo" push origin HEAD:main
```

当前项目已验证 SSH 远程读取成功。

## HTTPS 推送

适用于 SSH 不可用但 GitHub CLI 已登录的情况：

```bash
export PATH="$HOME/.local/bin:$PATH"
gh auth status --hostname github.com
git config --global --get-all credential.https://github.com.helper
```

如需切换本项目远程到 HTTPS，必须先取得用户确认：

```bash
git -C "$repo" remote set-url origin https://github.com/ltzc2018/vpipeworkflow.git
git -C "$repo" push origin HEAD:main
```

HTTPS 凭据助手为 `credential.https://github.com.helper=!gh auth git-credential`。不要复制、打印或写入 token、密码或私钥。

## 无副作用预检

真实推送前优先使用：

```bash
git -C "$repo" push --dry-run origin HEAD:main
```

若出现 `fetch first`，这是历史不一致提示，不是认证失败；先 fetch/rebase 或 merge，并由用户决定是否继续。

## Git LFS

本机已验证 `git-lfs/3.8.1`：

```bash
git lfs install --skip-repo
git -C "$repo" lfs status
```

大文件推送前必须确认 LFS 对象状态；不得把模型权重、真人素材或凭据文件误加入普通 Git。

## 安全规则

- 默认只读检查、`fetch` 和 `push --dry-run`。
- 未经用户明确授权，不执行真实 `git push`。
- 不使用 `--force` 或 `--force-with-lease`，除非用户明确指定目标分支和原因。
- 不把 SSH 私钥、GitHub token 或 credential store 内容写入记忆或技能。
- 远程与本地提交一致时，不创建空提交来“测试推送”。
