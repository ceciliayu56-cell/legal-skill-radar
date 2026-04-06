#!/usr/bin/env python3
"""
法律 Skill 雷达 - GitHub + Lawvable 数据源
输出到 ~/法律skill合集/YYYY-MM-DD.md
"""

import os
import json
import urllib.request
import urllib.parse
from datetime import datetime, timedelta, timezone

OUTPUT_DIR = os.path.expanduser(os.environ.get("LEGAL_RADAR_OUTPUT", "~/法律skill合集"))
TOKEN = os.environ.get("GITHUB_TOKEN", "")
MIN_STARS = 10

LEGAL_CORE_WORDS = [
    "legal", "law", "lawyer", "contract", "compliance", "litigation",
    "court", "attorney", "counsel", "regulatory", "jurisdiction",
    "clause", "agreement", "dispute", "arbitration", "due diligence",
]

TRACKS = {
    "争议解决": {
        "keywords": ["litigation", "dispute", "arbitration", "court", "lawsuit", "mediation", "debt recovery", "petition"],
        "scenario": "上传起诉状、答辩状或仲裁材料，AI自动提取争议焦点、生成答辩要点清单，节省律师2-3小时初步分析时间。",
    },
    "资本市场": {
        "keywords": ["securities", "ipo", "capital market", "prospectus", "stock", "equity", "listing"],
        "scenario": "上传招股书或信息披露文件，AI自动检查合规要点、标记风险条款，辅助律师快速完成合规审查。",
    },
    "公司并购": {
        "keywords": ["merger", "acquisition", "m&a", "due diligence", "takeover", "buyout", "nda", "playbook"],
        "scenario": "上传目标公司合同包，AI批量提取关键条款、识别异常条款，自动生成尽调摘要，将数百份合同的审查时间压缩到数小时。",
    },
    "企业合规": {
        "keywords": ["compliance", "regulatory", "gdpr", "aml", "kyc", "audit", "risk", "ai act", "nis2", "governance"],
        "scenario": "批量扫描供应商合同或内部制度文件，自动标记不合规条款和风险点，生成可直接汇报的合规报告。",
    },
    "基金": {
        "keywords": ["fund", "hedge fund", "private equity", "venture capital", "asset management", "lp", "gp", "panel", "rfp", "pitch"],
        "scenario": "上传LP协议、基金合同等文件，AI自动提取关键条款（分配机制、退出条款、GP权限），快速识别异常约定。",
    },
    "投资交易": {
        "keywords": ["transaction", "term sheet", "investment", "financing", "lending", "billing", "fee", "invoice", "engagement"],
        "scenario": "上传term sheet或交易协议，AI快速提取关键交易条款、对比市场惯例、识别潜在风险点，辅助谈判准备。",
    },
}

SEARCH_QUERIES = [
    "legal AI contract review",
    "law LLM agent lawyer",
    "legal compliance automation",
    "M&A due diligence AI",
    "securities regulatory AI",
    "litigation AI court",
]

def gh_request(url):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "legal-skill-radar",
        **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
    })
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read())

def github_search(query, since_days=30):
    since = (datetime.now(timezone.utc) - timedelta(days=since_days)).strftime("%Y-%m-%d")
    q = urllib.parse.quote(f"{query} pushed:>{since}")
    url = f"https://api.github.com/search/repositories?q={q}&sort=stars&order=desc&per_page=30"
    return gh_request(url)["items"]

def get_readme(full_name):
    try:
        import base64
        data = gh_request(f"https://api.github.com/repos/{full_name}/readme")
        content = base64.b64decode(data["content"]).decode("utf-8", errors="ignore")
        import re
        text = re.sub(r"[#*`\[\]!]", "", content)
        return re.sub(r"\n+", " ", text).strip()[:200]
    except Exception:
        return ""

def is_legal_repo(repo):
    text = " ".join([repo.get("name",""), repo.get("description","") or "", " ".join(repo.get("topics",[]))]).lower()
    return any(w in text for w in LEGAL_CORE_WORDS)

# Lawvable skill 列表（最后更新：2026-04-06，可用 opencli 手动刷新）
LAWVABLE_SKILLS = [
    "EU AI Act System Classifier",
    "AI Governance Reviewer",
    "EU AI Act Quick Assessment",
    "NIS2 Navigator",
    "EU AI Act Examination Report Generator",
    "EU AI Act High-Risk Implementation Readiness",
    "EU AI Act Obligations Mapper",
    "Engagement Terms Billing Guidelines",
    "Fee Arrangement Structuring",
    "Invoice Review Compliance",
    "Matter Allocation Instruction",
    "NDA Reviewer",
    "NIL Contract Reviewer",
    "Playbook Reviewer",
    "Tech Contract Negotiator",
    "Summary Debt Recovery Petition Drafter",
    "Panel Design Selection",
    "Panel Review Rationalisation",
    "Performance Scorecard",
    "RFP Pitch Management",
]

def fetch_lawvable_skills():
    """返回内置 Lawvable skill 列表（无需本地环境）"""
    print(f"Lawvable: 使用内置列表，共 {len(LAWVABLE_SKILLS)} 个 skill")
    return LAWVABLE_SKILLS

def classify_text(text):
    text = text.lower()
    matched = []
    for track, cfg in TRACKS.items():
        if any(kw in text for kw in cfg["keywords"]):
            matched.append(track)
    return matched or ["其他"]

def build_report(gh_classified, lawvable_skills):
    today = datetime.now().strftime("%Y-%m-%d")
    lines = [
        f"# 法律 Skill 雷达 — {today}",
        f"> 数据来源：GitHub + Lawvable | 时间范围：近1个月 | GitHub 最低 {MIN_STARS} star\n",
    ]

    # Lawvable 分类
    lawvable_classified = {t: [] for t in TRACKS}
    for skill in lawvable_skills:
        for track in classify_text(skill):
            if track in lawvable_classified:
                lawvable_classified[track].append(skill)

    for track, cfg in TRACKS.items():
        gh_repos = gh_classified.get(track, [])
        lv_skills = lawvable_classified.get(track, [])
        if not gh_repos and not lv_skills:
            continue

        lines.append(f"## {track}\n")
        lines.append(f"> **适用场景：** {cfg['scenario']}\n")

        if lv_skills:
            lines.append("**Lawvable Skills（可直接使用）：**")
            for s in lv_skills[:5]:
                lines.append(f"- {s} — [查看](https://www.lawvable.com/en/skills)")
            lines.append("")

        if gh_repos:
            lines.append("**GitHub 开源项目：**")
            for r in gh_repos[:3]:
                name = r["full_name"]
                url = r["html_url"]
                stars = r["stargazers_count"]
                desc = r.get("description") or "暂无描述"
                lines += [
                    f"- [{name}]({url}) ⭐{stars}",
                    f"  {desc}",
                    f"  **使用方式：** 访问 GitHub 查看 README，按文档部署",
                ]
            lines.append("")

    return "\n".join(lines)

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # GitHub
    seen, all_repos = set(), []
    for query in SEARCH_QUERIES:
        print(f"搜索 GitHub: {query}")
        try:
            for r in github_search(query):
                if r["id"] not in seen:
                    seen.add(r["id"])
                    all_repos.append(r)
        except Exception as e:
            print(f"  ⚠️ {e}")

    all_repos = [r for r in all_repos if r["stargazers_count"] >= MIN_STARS and is_legal_repo(r)]
    print(f"GitHub 过滤后 {len(all_repos)} 个项目")

    gh_classified = {t: [] for t in TRACKS}
    for repo in all_repos:
        for track in classify_text(" ".join([repo.get("name",""), repo.get("description","") or "", " ".join(repo.get("topics",[]))])):
            if track in gh_classified:
                gh_classified[track].append(repo)
    for t in gh_classified:
        gh_classified[t].sort(key=lambda r: r["stargazers_count"], reverse=True)

    # Lawvable
    lawvable_skills = fetch_lawvable_skills()
    print(f"Lawvable 获取 {len(lawvable_skills)} 个 skill")

    report = build_report(gh_classified, lawvable_skills)
    today = datetime.now().strftime("%Y-%m-%d")
    output_path = os.path.join(OUTPUT_DIR, f"{today}.md")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"\n✅ 报告已保存：{output_path}")

if __name__ == "__main__":
    main()
