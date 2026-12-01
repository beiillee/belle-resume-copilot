# Belle Resume Copilot

**A portable Agent Skill for evidence-based career records, job matching, resumes, and interview preparation.** This public package contains general workflows, schemas, scripts, and synthetic examples. Your real career data belongs in the separate private `belle-experience-vault` repository.

## Feature status

| Feature | Status |
|---|---|
| Agent Skills `SKILL.md`, Codex selector metadata, icon asset | Implemented |
| Vault JSON schema, validation, duplicate warnings, audit log, snapshots, rollback | Implemented and locally tested |
| Add, update, delete, read, import, export | Implemented; destructive delete requires an exact ID and is reversible from snapshot |
| JD keyword evidence mapping | Implemented as transparent lexical overlap; human interpretation still needed |
| Resume Markdown, DOCX, PDF | Implemented as local export scripts; PDF fits one A4 page or asks for a shorter draft; inspect DOCX rendering |
| Chinese and English resume drafting, STAR editing, evidence-based interview prep | Skill workflow supported; language reasoning is performed by the agent, not deterministic scripts |
| Custom GPT configuration and starters | Manual setup template implemented; no GPT has been created in the account |
| Automatic private GitHub sync / cross-agent connector | Not implemented; manual, user-authorized access only |
| Independent plugin with OAuth/MCP | Planned; see `PLUGIN_ROADMAP.md` |

## Install on macOS

### Codex user-level Skill

Current Codex releases load user skills from `~/.agents/skills/`. Copy this complete folder there and start a new Codex session:

```bash
mkdir -p ~/.agents/skills
cp -R belle-resume-copilot ~/.agents/skills/belle-resume-copilot
```

In Codex, invoke with `$belle-resume-copilot` or type `@`/`$` and select **Belle Resume Copilot** from the skill picker when shown. The selector displays the name, summary, and default prompt from `agents/openai.yaml`. The SVG is included as a portable icon asset; the current native skill metadata format does not define a portable icon field, so hosts may not display it.

For older Codex builds that use `~/.codex/skills/`, copy the same folder there instead. If both paths are supported by the installed version, install to one discovery path only to avoid duplicate picker entries.

### Claude Code

Copy the folder to `~/.claude/skills/belle-resume-copilot/` for user-wide use, or `.claude/skills/belle-resume-copilot/` in one project. Invoke with `/belle-resume-copilot` or ask for a resume/JD/interview task in natural language. Claude Code discovers the `SKILL.md` and supporting files from the skill directory.

### Other native Agent Skills hosts

Install the whole `belle-resume-copilot/` folder under that host's documented user or workspace skills directory. Keep `SKILL.md`, `references/`, `scripts/`, `agents/`, and `assets/` together. Invoke using the host's skill picker or its documented skill name syntax. If it does not support native skills, open `SKILL.md` and ask the agent to follow it; give separate explicit authorization and a private vault path before sharing personal data.

## Install from GitHub or ZIP

After the public repository is published, clone it and copy its `belle-resume-copilot/` directory to the target skill path:

```bash
git clone https://github.com/beiillee/belle-resume-copilot.git
cp -R belle-resume-copilot ~/.agents/skills/belle-resume-copilot
```

For offline use, extract the release ZIP, then copy the same skill directory. Verify `SKILL.md` exists at the installed folder root. Do not include the private vault in the ZIP.

## Use with the private vault

Default local vault path:

```text
~/Documents/Belle-Lab/004-Belle-Resume-Copilot/belle-experience-vault/
```

Set an alternate location with `BELLE_EXPERIENCE_VAULT`. Read the latest `data/experiences.json` before generating or changing personal content. The vault is not bundled with this public project. If another agent is involved, authorize it explicitly before providing the path or data.

```bash
python3 scripts/vault.py --vault "$HOME/Documents/Belle-Lab/004-Belle-Resume-Copilot/belle-experience-vault" validate
python3 scripts/vault.py --vault "$HOME/Documents/Belle-Lab/004-Belle-Resume-Copilot/belle-experience-vault" list
python3 scripts/match_jd.py ./jd.txt --vault "$HOME/Documents/Belle-Lab/004-Belle-Resume-Copilot/belle-experience-vault"
python3 scripts/resume.py --vault "$HOME/Documents/Belle-Lab/004-Belle-Resume-Copilot/belle-experience-vault" --language zh --format docx --output ./resume.docx
python3 scripts/resume.py --vault "$HOME/Documents/Belle-Lab/004-Belle-Resume-Copilot/belle-experience-vault" --language en --format pdf --output ./resume-en.pdf
```

See `references/schema.md`, `references/privacy-and-sync.md`, `PROMPTS.md`, and `CUSTOM_GPT_SETUP.md` for field meanings, authorization, and quick actions.

## Data management

- `list`, `show`, `validate`: inspect records.
- `add --record-json record.json`: add after the record passes validation.
- `update ID --patch-json patch.json`: update mutable fields and preserve a snapshot.
- `delete ID --confirm-record ID`: delete one exact record; the prior JSON remains in history for rollback.
- `collection-list/add/update/delete`: manage skill, certificate, award, or portfolio entries with snapshots and audit entries.
- `history`: view change entries and available snapshots.
- `rollback SNAPSHOT_FILENAME`: restore an earlier snapshot and keep a new snapshot of the current state.
- `export output.json`: create an explicit JSON export. `import source.json --confirm-import` replaces the authoritative data after validation and creates a snapshot.

Always review the diff and backup before changing the private authority. The private GitHub repository is the durable source of truth. A connector-enabled agent must fetch current `main` before reading or editing and send changes back only after explicit authorization. For terminal-only use, clone the private repository with your authenticated GitHub credentials and set `BELLE_EXPERIENCE_VAULT` to that clone; the local manager does not sync by itself.

## Update and uninstall

Update by pulling/downloading the new public skill, then replacing the installed skill folder. Back up any local changes first; do not copy private data into it. To uninstall, remove `~/.agents/skills/belle-resume-copilot/` (or the chosen host-specific folder). This does not delete the separate private vault.

## 中文说明

本仓库提供通用规则、数据结构、管理脚本、合成示例和测试；真实经历只放在独立私有库中。

- **Codex 用户级安装：** 将本目录复制到 `~/.agents/skills/belle-resume-copilot/`，新开会话后使用 `$belle-resume-copilot`，或在技能选择器搜索名称。旧版 Codex 可使用 `~/.codex/skills/`。
- **Claude Code：** 用户级复制到 `~/.claude/skills/belle-resume-copilot/`，项目级复制到 `.claude/skills/`；可用 `/belle-resume-copilot` 或直接描述任务。
- **其他 Agent：** 按其 Agent Skills 规范把整个目录放进技能目录；不支持原生技能时，读取 `SKILL.md` 后再按需明确授权读取私有库。
- **GitHub/ZIP：** 克隆或解压公开仓库，再复制技能目录；绝不可把私有经历库放入公开包。
- **管理经历：** 使用 `scripts/vault.py` 的 `list/show/add/update/delete/history/rollback/import/export` 命令。删除需要确认准确 ID，所有变更均有快照和日志。
- **岗位匹配与导出：** `match_jd.py` 给出关键词重叠证据；`resume.py` 可生成中文/英文 Markdown、Word 或 PDF。匹配脚本不替代 Agent 对岗位语义的判断，PDF/Word 需检查分页及显示效果。
- **PDF 依赖：** 在虚拟环境中执行 `python3 -m pip install -r requirements-pdf.txt`。DOCX 和 Markdown 导出仅依赖 Python 标准库。
- **更新/卸载：** 备份技能目录后用新版替换；卸载只删除对应 Agent 的 Skill 文件夹，不会删除私有经历库。

自定义 GPT 配置请看 `CUSTOM_GPT_SETUP.md`。当前方案是手动在 GPT Builder 配置，Knowledge 中的私有数据副本不会自动同步。独立插件仍属规划，见 `PLUGIN_ROADMAP.md`。
