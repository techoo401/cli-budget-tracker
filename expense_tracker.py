
"""
Simple CLI Expense Tracker
- Stores records in expenses.json (in same folder)
- Add expenses, list them, show monthly summary and top categories
Usage examples:
  python expense_tracker.py add "Lunch" 150 food
  python expense_tracker.py list
  python expense_tracker.py summary 2025-09
  python expense_tracker.py top 3
"""

import sys
import json
from datetime import datetime
from collections import defaultdict, Counter
from pathlib import Path

DB_PATH = Path(__file__).with_name("expenses.json")

def load_db():
    if not DB_PATH.exists():
        return []
    with open(DB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def save_db(records):
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

def add_expense(description, amount, category, date_str=None):
    try:
        amount = float(amount)
    except ValueError:
        print("Amount should be a number.")
        return
    date = date_str or datetime.now().strftime("%Y-%m-%d")
    # validate date
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        print("Date must be YYYY-MM-DD")
        return
    records = load_db()
    records.append({
        "description": description,
        "amount": amount,
        "category": category,
        "date": date
    })
    save_db(records)
    print(f"Added: {description} — {amount} — {category} — {date}")

def list_expenses(limit=None):
    records = load_db()
    if not records:
        print("No expenses recorded yet.")
        return
    # sort by date desc
    records_sorted = sorted(records, key=lambda r: r["date"], reverse=True)
    if limit:
        records_sorted = records_sorted[:limit]
    print(f"{'Date':10}  {'Amount':8}  {'Category':10}  Description")
    print("-"*60)
    for r in records_sorted:
        print(f"{r['date']:10}  {r['amount']:8.2f}  {r['category']:10}  {r['description']}")

def summary(month):
    """month format: YYYY-MM"""
    records = load_db()
    if not records:
        print("No records to summarize.")
        return
    filtered = [r for r in records if r["date"].startswith(month)]
    if not filtered:
        print(f"No records for {month}.")
        return
    total = sum(r["amount"] for r in filtered)
    by_cat = defaultdict(float)
    for r in filtered:
        by_cat[r["category"]] += r["amount"]
    print(f"Summary for {month}")
    print(f"Total spent: {total:.2f}")
    print("By category:")
    for cat, amt in sorted(by_cat.items(), key=lambda kv: kv[1], reverse=True):
        print(f"  {cat:12} {amt:8.2f}")

def top_categories(n=3):
    records = load_db()
    if not records:
        print("No records.")
        return
    counter = Counter()
    for r in records:
        counter[r["category"]] += r["amount"]
    print(f"Top {n} categories by spend:")
    for i, (cat, amt) in enumerate(counter.most_common(n), 1):
        print(f"{i}. {cat:12} {amt:8.2f}")

def help_text():
    print(__doc__)

def main(argv):
    if len(argv) < 2:
        help_text()
        return
    cmd = argv[1].lower()
    if cmd == "add":
        if len(argv) < 5:
            print("Usage: add \"description\" amount category [YYYY-MM-DD]")
            return
        desc = argv[2]
        amt = argv[3]
        cat = argv[4]
        date = argv[5] if len(argv) >= 6 else None
        add_expense(desc, amt, cat, date)
    elif cmd == "list":
        limit = int(argv[2]) if len(argv) >= 3 else None
        list_expenses(limit)
    elif cmd == "summary":
        if len(argv) < 3:
            print("Usage: summary YYYY-MM")
            return
        summary(argv[2])
    elif cmd == "top":
        n = int(argv[2]) if len(argv) >= 3 else 3
        top_categories(n)
    elif cmd in ("-h", "--help", "help"):
        help_text()
    else:
        print("Unknown command.")
        help_text()

if __name__ == "__main__":
    main(sys.argv)
