"""毎月19日に動いて、20日のウェル活で買う物リストを作る。
標準出力に「買う日(YYYY-MM-DD)」、list.md に買い物リスト本文を書き出す。"""
import csv, sys, datetime as dt

BUFFER = 5  # 切れる5日前までに買っておきたい(余裕日数)

def next_20th(d):
    if d.day <= 20:
        return d.replace(day=20)
    y, m = (d.year + 1, 1) if d.month == 12 else (d.year, d.month + 1)
    return dt.date(y, m, 20)

today = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date.today()
buy_date = next_20th(today)
following = next_20th(buy_date + dt.timedelta(days=1))  # その次の20日

need, check, later = [], [], []
with open("items.csv", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        if not row["cycle_days"]:
            check.append(row["name"])
            continue
        runs_out = dt.date.fromisoformat(row["runs_out"])
        # 次の20日(following)までに切れそうなら、今回買う
        if runs_out - dt.timedelta(days=BUFFER) < following:
            need.append((row["name"], runs_out))
        else:
            later.append((row["name"], runs_out))

lines = [f"## 🛒 {buy_date} ウェル活で買う物", ""]
lines += [f"- [ ] {n}　(今の分が切れる予定: {r})" for n, r in need] or ["- 今回は買う物なし 🎉"]
if check:
    lines += ["", "## 👀 在庫を見て決める物(サイクル不明)", ""]
    lines += [f"- [ ] {n}" for n in check]
lines += ["", "---", "買い終わったら、上の □ にチェックを入れて、このIssueを「Close」してください。", "チェックした物だけ、自動で在庫の記録(items.csv)が更新されます。"]
lines += ["", "<details><summary>今回は買わない物</summary>", ""]
lines += [f"- {n}(切れる予定: {r})" for n, r in sorted(later, key=lambda x: x[1])]
lines += ["", "</details>"]
open("list.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(buy_date)
