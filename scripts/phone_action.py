"""スマホのページから届いた「商品の追加・更新・削除」を items.csv に反映する。"""
import csv, os, re, sys, datetime as dt

def fail(msg):
    print("❌ " + msg)
    sys.exit(1)

def jst_today():
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date()

body = os.environ.get("ISSUE_BODY", "")
params = {}
for line in body.splitlines():
    m = re.match(r"\s*([a-z_]+)\s*:\s*(.*?)\s*$", line)
    if m:
        params[m.group(1)] = m.group(2)

action = params.get("action", "")
name = params.get("name", "").replace(",", "、").strip()
if not name or len(name) > 60 or re.search(r'[\r\n"]', name):
    fail("商品名が正しくありません(空・長すぎ・使えない文字)")

cycle = params.get("cycle_days", "")
if cycle and not (cycle.isdigit() and 1 <= int(cycle) <= 3650):
    fail("日数は1〜3650の数字で入れてください")
runs_out = params.get("runs_out", "")
if runs_out:
    try:
        dt.date.fromisoformat(runs_out)
    except ValueError:
        fail("切れる予定日の形式が正しくありません")

with open("items.csv", encoding="utf-8") as f:
    rows = [{"name": r["name"], "cycle_days": r.get("cycle_days") or "", "runs_out": r.get("runs_out") or ""}
            for r in csv.DictReader(f)]
target = next((r for r in rows if r["name"] == name), None)

if action == "save":
    if target:
        if cycle:
            target["cycle_days"] = cycle
        if runs_out:
            target["runs_out"] = runs_out
        print(f"✅ 更新しました: {name}(日数 {target['cycle_days'] or 'なし'}、切れる予定日 {target['runs_out'] or 'なし'})")
    else:
        new = {"name": name, "cycle_days": cycle,
               "runs_out": runs_out or (str(jst_today()) if cycle else "")}
        rows.append(new)
        print(f"✅ 追加しました: {name}(日数 {cycle or 'なし'}、切れる予定日 {new['runs_out'] or 'なし'})")
elif action == "remove":
    if not target:
        fail(f"「{name}」は見つかりませんでした")
    rows.remove(target)
    print(f"✅ 削除しました: {name}")
else:
    fail("操作(action)が分かりません")

with open("items.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["name", "cycle_days", "runs_out"])
    w.writeheader()
    w.writerows(rows)
