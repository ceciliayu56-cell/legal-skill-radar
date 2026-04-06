---
name: legal-skill-radar
description: 法律赛道 AI Skill 雷达。从 GitHub 和 Lawvable 抓取法律领域热门 AI 工具，按争议解决、资本市场、公司并购、企业合规、基金、投资交易六个赛道分类，生成 Markdown 报告存到本地，并推送给用户。触发词：法律skill雷达、更新法律工具报告、抓取法律AI工具、生成法律周报。
---

# Legal Skill Radar

## 前置条件

- `opencli` 已安装（`npm install -g @jackwener/opencli`）且 Chrome 扩展已连接（`opencli doctor` 全绿）
- GitHub Token 已存入环境变量：`echo "GITHUB_TOKEN=xxx" >> ~/.openclaw/.env`
- 输出目录：默认 `~/法律skill合集/`，可通过环境变量 `LEGAL_RADAR_OUTPUT` 自定义

## 执行步骤

1. 加载环境变量并运行脚本：
   ```bash
   source ~/.openclaw/.env && python3 /Users/cici_yu/.openclaw/workspace/skills/legal-skill-radar/scripts/fetch_legal_skills.py
   ```
2. 读取生成的报告：`~/法律skill合集/YYYY-MM-DD.md`
3. 将报告内容发送给用户

## 数据源

| 来源 | 方式 | 筛选条件 |
|------|------|----------|
| GitHub | Search API | 近1个月有更新、≥10 star、描述含法律核心词 |
| Lawvable | opencli 浏览器抓取 | 全量 skill 列表 |

## 六个赛道分类关键词

- **争议解决**：litigation, dispute, arbitration, court, debt recovery
- **资本市场**：securities, ipo, capital market, prospectus, equity
- **公司并购**：merger, acquisition, m&a, due diligence, nda, playbook
- **企业合规**：compliance, regulatory, gdpr, aml, ai act, nis2, governance
- **基金**：fund, private equity, venture capital, lp, gp, panel, rfp
- **投资交易**：transaction, term sheet, investment, financing, billing, fee

## 自动化（cron）

每周一早9点自动运行，已通过 OpenClaw cron 配置（job id: `f970c760-6d44-4364-9564-7e535f85f4eb`）。

手动触发：
```bash
source ~/.openclaw/.env && python3 /Users/cici_yu/.openclaw/workspace/skills/legal-skill-radar/scripts/fetch_legal_skills.py
```

## 脚本位置

`skills/legal-skill-radar/scripts/fetch_legal_skills.py`

参数可在脚本顶部调整：
- `MIN_STARS`：GitHub 最低 star 数（默认10）
- `since_days`：时间范围（默认30天）
