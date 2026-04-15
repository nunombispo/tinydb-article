# TinyDB Task Manager

Companion project for the article **"TinyDB: The Lightweight Database That Lives Inside Your Python App"** published on [developer-service.blog](https://developer-service.blog).

Built with [TinyDB](https://tinydb.readthedocs.io/), [Typer](https://typer.tiangolo.com/), and [Rich](https://rich.readthedocs.io/).

---

## What This Project Demonstrates

| Concept | Where to look |
|---|---|
| Opening a database and named tables | `db.py` |
| Inserting documents | `models.py` → `add_task()` |
| Querying with `Query` and `.search()` | `models.py` → `get_pending_tasks()`, `search_tasks()` |
| Updating documents | `models.py` → `mark_done()`, `mark_pending()` |
| Upsert logic | `models.py` → `upsert_task()` |
| Deleting with cascade | `models.py` → `delete_task()` |
| Cross-table references via `doc_id` | `models.py` → `add_note()`, `get_notes_for_task()` |
| `MemoryStorage` for tests | `conftest.py` |

---

## Installation

```bash
git clone https://github.com/nunombispo/tinydb-article
cd tinydb-article
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

---

## Usage

```bash
# Add tasks
tasks add "Write TinyDB article"
tasks add "Review PR #42"
tasks add "Deploy staging"

# List pending tasks (default)
tasks list

# List all tasks including completed
tasks list --all

# List only completed tasks
tasks list --done

# Mark a task as done
tasks done 1

# Reopen a completed task
tasks reopen 1

# Search by keyword
tasks search "article"

# Add a note to a task
tasks note 1 "Check the MemoryStorage section in the docs"

# Show notes for a task
tasks notes 1

# Delete a task (and its notes)
tasks delete 2
tasks delete 2 --yes   # skip confirmation
```

---

## Project Structure

```text
tinydb-article/
├── db.py            # Database initialisation and table accessors
├── models.py        # All TinyDB operations (tasks and notes)
├── display.py       # Rich rendering helpers
├── cli.py           # Typer CLI commands
├── conftest.py      # In-memory DB fixtures (MemoryStorage)
├── test_models.py   # Model-level tests
├── pyproject.toml
└── README.md
```

---

## Running the Tests

```bash
pytest test_models.py
pytest --cov=. test_models.py
```

All tests use `MemoryStorage` — no files are written to disk.

---

## Data Storage

Tasks and notes are stored in `~/.task_manager/tasks.json`. Open it in any text editor to inspect the raw data — that's one of TinyDB's features.
