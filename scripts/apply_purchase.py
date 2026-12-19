"""Issueを閉じたとき、チェック済みの物の「切れる予定日」を延ばす。"""
import csv, os, re, datetime as dt

title = os.environ["ISSUE_TITLE"]
body = os.environ["ISSUE_BODY"]
buy_date = dt.date.fromisoformat(re.search(r"\d{4}-\d{2}-\d{2}", title).group())

bought = set()
for line in body.splitlines():
    m = re.match(r"- \[[xX]\] (.+?)(　\(今の分が切れる予定.*)?$", line.strip())
    if m:
        bought.add(m.group(1).strip())

rows = list(csv.DictReader(open("items.csv", encoding="utf-8")))
for row in rows:
    if row["name"] in bought and row["cycle_days"]:
        old = dt.date.fromisoformat(row["runs_out"])
        # まだ残っていたら、その残りの後ろに足す
        start = max(old, buy_date)
        row["runs_out"] = (start + dt.timedelta(days=int(row["cycle_days"]))).isoformat()
        print("更新:", row["name"], "->", row["runs_out"])

with open("items.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["name", "cycle_days", "runs_out"])
    w.writeheader()
    w.writerows(rows)
