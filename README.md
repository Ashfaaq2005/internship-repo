# internship-repo
# Personal Expense Tracker CLI

A menu-driven Python command-line app for tracking daily expenses. No
external dependencies — just the Python standard library.

## Run it

```bash
python expense_tracker.py
```

It uses two files in the same folder:
- `expenses.csv` — your expense records. Ships pre-loaded with 50 sample
  expenses from Jan 1-25, 2026 across Food, Transport, Entertainment,
  Shopping, Bills, Healthcare, Education, Travel, Rent, and Others, each
  with a payment mode (Cash, UPI, Credit Card, Debit Card, Net Banking).
- `categories.csv` — your category list, created automatically on first
  run if missing.

Both are plain CSV, so you can also open them in Excel/Sheets if you want.
Delete `expenses.csv` if you'd rather start from an empty list.

## Menu options

1. **Add expense** — enter date, category, amount, description, payment mode
2. **View expenses** — see everything, or filter by date range / category / payment mode
3. **Edit expense** — pick an ID, update any field (blank = keep current value)
4. **Delete expense** — pick an ID, confirm before it's removed
5. **Manage categories** — add or remove categories
6. **Monthly summary** — totals grouped by month, broken down by category and payment mode
7. **Weekly summary** — totals grouped by ISO week, broken down by category and payment mode
8. **Exit**

## Notes on the code

- `load_expenses`/`save_expenses` and `load_categories`/`save_categories`
  handle all file I/O — everything else works on plain lists/dicts in memory.
- Every user input goes through a `validate_*` or `prompt_*` helper that
  loops until it gets a value it can accept, so bad input never crashes
  the program.
- `summarize()` is a single generic function used by both the monthly and
  weekly summaries — only the "group by" key differs.
