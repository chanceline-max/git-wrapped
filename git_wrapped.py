#!/usr/bin/env python3
"""
git-wrapped: Turn any local Git repository into a shareable Year-in-Code HTML report.
Zero dependencies. 100% offline. Python 3.8+.
"""
import argparse
import collections
import datetime
import html
import json
import os
import subprocess
import sys


def run_git(repo, args):
    res = subprocess.run(
        ["git", "-C", repo] + args,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if res.returncode != 0:
        raise RuntimeError(res.stderr.strip() or f"git {' '.join(args)} failed")
    return res.stdout


def parse_repo(repo, year, author=None):
    cmd = [
        "log",
        f"--since={year}-01-01 00:00:00",
        f"--until={year}-12-31 23:59:59",
        "--date=iso-strict",
        "--pretty=format:===COMMIT===%H%x1f%an%x1f%ad%x1f%s",
        "--numstat",
    ]
    if author:
        cmd.append(f"--author={author}")
    raw = run_git(repo, cmd)
    commits = []
    cur = None
    for line in raw.splitlines():
        if line.startswith("===COMMIT==="):
            if cur:
                commits.append(cur)
            parts = line[len("===COMMIT==="):].split("\x1f")
            if len(parts) < 4:
                cur = None
                continue
            date_value = parts[2]
            if date_value.endswith("Z"):
                date_value = date_value[:-1] + "+00:00"
            dt = datetime.datetime.fromisoformat(date_value)
            cur = {
                "hash": parts[0],
                "author": parts[1],
                "dt": dt,
                "subject": parts[3],
                "added": 0,
                "deleted": 0,
                "files": [],
            }
        elif cur and "\t" in line:
            segs = line.split("\t")
            if len(segs) >= 3:
                a, d, path = segs[0], segs[1], segs[2]
                if a.isdigit():
                    cur["added"] += int(a)
                if d.isdigit():
                    cur["deleted"] += int(d)
                cur["files"].append(path)
    if cur:
        commits.append(cur)
    return commits


def compute_streak(dates):
    if not dates:
        return 0
    ordered = sorted(set(dates))
    best = cur = 1
    for i in range(1, len(ordered)):
        if (ordered[i] - ordered[i - 1]).days == 1:
            cur += 1
            best = max(best, cur)
        else:
            cur = 1
    return best


def classify_persona(hours, weekdays, total):
    if not total:
        return ("Ghost Committer", "No commits found for this filter yet.")
    night = sum(hours[h] for h in list(range(22, 24)) + list(range(0, 5)))
    morning = sum(hours[h] for h in range(5, 11))
    weekend = weekdays[5] + weekdays[6]
    if night / total >= 0.30:
        return ("Night Owl Architect", "Your best code ships after dark when Slack goes quiet.")
    if weekend / total >= 0.30:
        return ("Weekend Warrior", "While others rest, you are shipping side quests.")
    if morning / total >= 0.35:
        return ("Early Bird Builder", "Coffee in hand, PRs merged before lunch.")
    return ("Steady Shipper", "Consistent, disciplined, and relentlessly shipping.")


def build_html(repo_name, year, commits):
    total_commits = len(commits)
    total_added = sum(c["added"] for c in commits)
    total_deleted = sum(c["deleted"] for c in commits)
    dates = [c["dt"].date() for c in commits]
    active_days = len(set(dates))
    streak = compute_streak(dates)

    hours = collections.Counter(c["dt"].hour for c in commits)
    weekdays = collections.Counter(c["dt"].weekday() for c in commits)
    months = collections.Counter(c["dt"].month for c in commits)
    authors = collections.Counter(c["author"] for c in commits)
    ext_counter = collections.Counter()
    file_counter = collections.Counter()
    friday_late = 0

    for c in commits:
        if c["dt"].weekday() == 4 and c["dt"].hour >= 17:
            friday_late += 1
        for f in c["files"]:
            file_counter[f] += 1
            ext = os.path.splitext(f)[1].lower().lstrip(".") or "other"
            ext_counter[ext] += 1

    peak_hour = hours.most_common(1)[0][0] if hours else 0
    wd_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    peak_day = wd_names[weekdays.most_common(1)[0][0]] if weekdays else "N/A"
    persona_title, persona_desc = classify_persona(hours, weekdays, total_commits)

    top_exts = ext_counter.most_common(6)
    top_files = file_counter.most_common(5)
    top_authors = authors.most_common(5)

    month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    month_vals = [months[m] for m in range(1, 13)]
    max_m = max(month_vals) if any(month_vals) else 1
    month_bars = "".join(
        f'<div class="mcol"><div class="mbar" style="height:{max(4, int(v / max_m * 100))}%" title="{month_labels[i]}: {v}"></div><span>{month_labels[i]}</span></div>'
        for i, v in enumerate(month_vals)
    )

    hour_max = max(hours.values()) if hours else 1
    hour_bars = "".join(
        f'<div class="hcol"><div class="hbar" style="height:{max(4, int(hours[h] / hour_max * 100))}%" title="{h:02d}:00 — {hours[h]} commits"></div><span>{h if h % 3 == 0 else ""}</span></div>'
        for h in range(24)
    )

    ext_rows = "".join(
        f'<div class="row"><span>.{html.escape(ext)}</span><b>{cnt} edits</b></div>'
        for ext, cnt in top_exts
    ) or '<div class="row"><span>No file stats</span><b>0</b></div>'

    file_rows = "".join(
        f'<div class="row"><span class="mono">{html.escape(f)}</span><b>{cnt}x</b></div>'
        for f, cnt in top_files
    ) or '<div class="row"><span>No files</span><b>0</b></div>'

    author_rows = "".join(
        f'<div class="row"><span>{html.escape(a)}</span><b>{cnt} commits</b></div>'
        for a, cnt in top_authors
    ) or '<div class="row"><span>No authors</span><b>0</b></div>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(repo_name)} · Git Wrapped {year}</title>
<style>
:root{{--bg:#090b10;--card:#131722;--bd:#232a3b;--tx:#f1f5f9;--mu:#94a3b8;--ac:#38bdf8;--gn:#4ade80;--pk:#f472b6;--yl:#facc15}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:radial-gradient(circle at top,#172038 0%,var(--bg) 60%);color:var(--tx);padding:24px 16px;min-height:100vh}}
.wrap{{max-width:920px;margin:0 auto}}
.hero{{background:linear-gradient(135deg,#1e293b,#0f172a);border:1px solid var(--bd);border-radius:16px;padding:28px;margin-bottom:16px;position:relative;overflow:hidden}}
.tag{{display:inline-block;font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;padding:4px 10px;border-radius:99px;background:#38bdf822;color:var(--ac);border:1px solid #38bdf855;margin-bottom:10px}}
h1{{font-size:32px;line-height:1.2;margin-bottom:6px}}
.persona{{font-size:18px;font-weight:700;color:var(--pk);margin-top:8px}}
.pdesc{{color:var(--mu);margin-top:2px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin-bottom:16px}}
.kpi{{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:16px}}
.kpi span{{font-size:12px;color:var(--mu)}}
.kpi b{{display:block;font-size:26px;margin-top:4px}}
.gn{{color:var(--gn)}}.ac{{color:var(--ac)}}.yl{{color:var(--yl)}}.pk{{color:var(--pk)}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:14px}}
@media(max-width:720px){{.grid{{grid-template-columns:1fr}}}}
.card{{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:18px}}
.card h2{{font-size:14px;text-transform:uppercase;letter-spacing:.05em;color:var(--mu);margin-bottom:14px}}
.chart{{display:flex;align-items:flex-end;gap:6px;height:120px;padding-top:8px}}
.mcol,.hcol{{flex:1;display:flex;flex-direction:column;align-items:center;height:100%;justify-content:flex-end;gap:4px}}
.mbar{{width:100%;background:linear-gradient(180deg,var(--ac),#6366f1);border-radius:4px 4px 0 0;min-height:4px}}
.hbar{{width:100%;background:linear-gradient(180deg,var(--pk),#a855f7);border-radius:3px 3px 0 0;min-height:4px}}
.mcol span,.hcol span{{font-size:10px;color:var(--mu);height:14px}}
.row{{display:flex;justify-content:space-between;align-items:center;padding:7px 0;border-bottom:1px solid #1e2433;gap:12px}}
.row:last-child{{border-bottom:0}}
.mono{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
footer{{text-align:center;color:var(--mu);font-size:12px;margin-top:18px}}
@media print{{body{{background:#090b10;-webkit-print-color-adjust:exact;print-color-adjust:exact}}}}
</style>
</head>
<body>
<div class="wrap">
  <div class="hero">
    <div class="tag">Git Wrapped · {year}</div>
    <h1>{html.escape(repo_name)}</h1>
    <div class="persona">{html.escape(persona_title)}</div>
    <div class="pdesc">{html.escape(persona_desc)} · Peak time: {peak_day} around {peak_hour:02d}:00</div>
  </div>

  <div class="kpis">
    <div class="kpi"><span>Total Commits</span><b class="ac">{total_commits:,}</b></div>
    <div class="kpi"><span>Lines Shipped</span><b class="gn">+{total_added:,}</b></div>
    <div class="kpi"><span>Lines Deleted</span><b class="pk">-{total_deleted:,}</b></div>
    <div class="kpi"><span>Longest Streak</span><b class="yl">{streak} days</b></div>
    <div class="kpi"><span>Active Days</span><b>{active_days}</b></div>
    <div class="kpi"><span>Friday 5PM+ Commits</span><b>{friday_late}</b></div>
  </div>

  <div class="grid">
    <div class="card"><h2>Monthly Momentum</h2><div class="chart">{month_bars}</div></div>
    <div class="card"><h2>Commits by Hour (0–23)</h2><div class="chart">{hour_bars}</div></div>
  </div>

  <div class="grid">
    <div class="card"><h2>Top File Types</h2>{ext_rows}</div>
    <div class="card"><h2>Most Edited Files</h2>{file_rows}</div>
  </div>

  <div class="card"><h2>Top Contributors</h2>{author_rows}</div>
  <footer>Generated locally by git-wrapped · 100% offline · Zero dependencies</footer>
</div>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description="Generate a Spotify-Wrapped-style HTML report for any Git repo.")
    parser.add_argument("repo", nargs="?", default=".", help="Path to local Git repository (default: current dir)")
    parser.add_argument("--year", type=int, default=datetime.date.today().year, help="Target year (default: current year)")
    parser.add_argument("--author", default=None, help="Filter commits by author name/email")
    parser.add_argument("-o", "--output", default=None, help="Output HTML file path")
    args = parser.parse_args()

    repo = os.path.abspath(args.repo)
    repo_name = os.path.basename(repo)
    commits = parse_repo(repo, args.year, args.author)
    out_path = args.output or f"git-wrapped-{args.year}.html"
    report = build_html(repo_name, args.year, commits)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"Generated {out_path} ({len(commits)} commits analyzed for {repo_name} in {args.year}).")


if __name__ == "__main__":
    main()
