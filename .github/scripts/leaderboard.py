"""Builds LEADERBOARD.md, challenge/progress.csv and one progress card per student.

Who is in  : everyone with an OPEN "[55 Challenge]" issue. Close an issue to remove a student.
What counts: a table row on the student's GitHub home page (username/username README)
             that has a day number from 1 to 55 and a LinkedIn post link.
"""
import csv
import datetime as dt
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

REPO = "CloudDevOpsHub/MultiCloud-DevOps-AI-Challenge"
TOTAL = 55
QUIET_AFTER = 5  # days without a new entry
FIELDS = ["username", "days", "latest_post", "last_progress", "joined"]

ROW = re.compile(r"^\s*\|?\s*(?:\*\*)?(?:day|session)?[\s-]*0*(\d{1,2})(?:\*\*)?\s*\|(.*)$", re.I)
POST = re.compile(
    r"https?://(?:[a-z]{2,3}\.)?linkedin\.com/(?:posts|feed/update|pulse)/(?!\.)[^\s()|<>\[\]\"'`?#]+"
    r"|https?://lnkd\.in/[^\s()|<>\[\]\"'`?#]+", re.I)
LOGIN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,38}")


def get(url, token=None):
    headers = {"User-Agent": "challenge-leaderboard"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def students(token):
    """Username -> date joined, oldest first."""
    found, page = {}, 1
    while True:
        batch = json.loads(get(
            f"https://api.github.com/repos/{REPO}/issues"
            f"?state=open&sort=created&direction=asc&per_page=100&page={page}", token))
        for issue in batch:
            login = issue["user"]["login"]
            if ("pull_request" not in issue and issue["title"].startswith("[55 Challenge]")
                    and LOGIN.fullmatch(login)):
                found.setdefault(login, issue["created_at"][:10])
        if len(batch) < 100:
            return found
        page += 1


def home_page(login):
    """README text, "" if the student has no home page yet, None if GitHub did not answer."""
    try:
        return get(f"https://raw.githubusercontent.com/{login}/{login}/HEAD/README.md")
    except urllib.error.HTTPError as e:
        return "" if e.code == 404 else None
    except OSError:
        return None


def read_days(text):
    """Day number -> LinkedIn link. The same link is counted only once."""
    days, used = {}, set()
    for line in text.splitlines():
        row = ROW.match(line)
        post = POST.search(row.group(2)) if row else None
        if not post or not 1 <= int(row.group(1)) <= TOTAL:
            continue
        link = post.group(0)
        if link.lower() not in used:
            used.add(link.lower())
            days.setdefault(int(row.group(1)), link)
    return days


def level(n):
    for need, name in ((55, "🏆 Champion"), (40, "🥇 Gold"), (25, "🥈 Silver"), (10, "🥉 Bronze"), (1, "🌱 Started")):
        if n >= need:
            return name
    return "👋 Joined"


def card(login, days):
    n = len(days)
    cells = "".join(
        f'<rect x="{24 + (d - 1) % 11 * 25}" y="{92 + (d - 1) // 11 * 19}" width="20" height="14" rx="3" '
        f'fill="{"#f7941d" if d in days else "#1d3350"}"/>' for d in range(1, TOTAL + 1))
    font = 'font-family="Segoe UI,Helvetica,Arial,sans-serif"'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="480" height="230" viewBox="0 0 480 230" role="img" '
        f'aria-label="{login}: {n} of {TOTAL} sessions done">'
        f'<rect width="480" height="230" rx="12" fill="#010b19"/>'
        f'<text x="24" y="38" {font} font-size="19" font-weight="700" fill="#fff">55 Sessions Challenge</text>'
        f'<text x="24" y="62" {font} font-size="14" fill="#b8c7da">Multi Cloud + DevOps with AI</text>'
        f'{cells}'
        f'<text x="388" y="134" {font} font-size="46" font-weight="700" fill="#f7941d" text-anchor="middle">{n}</text>'
        f'<text x="388" y="160" {font} font-size="14" fill="#fff" text-anchor="middle">of {TOTAL} sessions</text>'
        f'<text x="24" y="212" {font} font-size="13" fill="#b8c7da">@{login}</text>'
        f'<text x="456" y="212" {font} font-size="13" font-weight="700" fill="#fff" text-anchor="end">CloudDevOpsHub</text>'
        f'</svg>\n')


def main(root=Path("."), today=None):
    today = today or (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=5, minutes=30)).date()
    folder = root / "challenge"
    cards = folder / "cards"
    cards.mkdir(parents=True, exist_ok=True)
    table = folder / "progress.csv"
    old = {}
    if table.exists():
        with table.open(newline="", encoding="utf-8") as f:
            old = {r["username"]: r for r in csv.DictReader(f)}

    rows = []
    for login, joined in students(os.environ.get("GITHUB_TOKEN")).items():
        before = old.get(login)
        text = home_page(login)
        if text is None and before:      # GitHub did not answer: keep the last known numbers
            rows.append(before)
            continue
        days = read_days(text or "")
        moved = len(days) > int(before["days"]) if before else bool(days)
        rows.append({
            "username": login, "days": len(days),
            "latest_post": days[max(days)] if days else "",
            "last_progress": str(today) if moved else (before or {}).get("last_progress") or joined,
            "joined": joined})
        (cards / f"{login}.svg").write_text(card(login, days), encoding="utf-8")

    for f in cards.glob("*.svg"):
        if f.stem not in {r["username"] for r in rows}:
            f.unlink()

    rows.sort(key=lambda r: (-int(r["days"]), r["joined"], r["username"].lower()))
    with table.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    out = ["# 🏆 55 Sessions Challenge Leaderboard", "",
           "Updated automatically, morning and night. [Join the challenge](CHALLENGE.md)", "",
           f"**{len(rows)}** joined · **{sum(int(r['days']) for r in rows)}** sessions completed · "
           f"**{sum(int(r['days']) >= TOTAL for r in rows)}** finished", "",
           "| Rank | Student | Sessions | Level | Latest LinkedIn post |", "|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        post = f"[Read]({r['latest_post']})" if r["latest_post"] else "Not yet"
        out.append(f"| {i} | [{r['username']}](https://github.com/{r['username']}) | "
                   f"{r['days']} / {TOTAL} | {level(int(r['days']))} | {post} |")
    if not rows:
        out.append("| 1 | Could be you! | 0 / 55 | 👋 | Not yet |")
    (root / "LEADERBOARD.md").write_text("\n".join(out) + "\n", encoding="utf-8")

    quiet = [r for r in rows if int(r["days"]) < TOTAL
             and (today - dt.date.fromisoformat(r["last_progress"])).days >= QUIET_AFTER]
    summary = [f"### Quiet for {QUIET_AFTER}+ days: {len(quiet)} of {len(rows)}", ""]
    summary += [f"- {r['username']}: {r['days']} sessions, last entry {r['last_progress']}" for r in quiet]
    print("\n".join(summary))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write("\n".join(summary) + "\n")


if __name__ == "__main__":
    main()
