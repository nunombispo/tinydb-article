"""Database initialisation and table accessors."""

from pathlib import Path

from tinydb import TinyDB
from tinydb.storages import MemoryStorage

# Default path for the production database
DEFAULT_DB_PATH = Path.home() / ".task_manager" / "tasks.json"


def get_db(db_path: Path | None = None, in_memory: bool = False) -> TinyDB:
    """Open (or create) the TinyDB database.

    Args:
        db_path: Path to the JSON file. Defaults to ~/.task_manager/tasks.json.
        in_memory: If True, use MemoryStorage instead of the JSON file.
                   Useful for tests and ephemeral sessions.

    Returns:
        An open TinyDB instance.
    """
    if in_memory:
        return TinyDB(storage=MemoryStorage)

    path = db_path or DEFAULT_DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    return TinyDB(path)


def get_tables(db: TinyDB) -> tuple:
    """Return the named tables used by the application.

    Using named tables instead of the default _default table keeps
    tasks and notes clearly separated inside the same JSON file.

    Args:
        db: An open TinyDB instance.

    Returns:
        A (tasks, notes) tuple of TinyDB Table objects.
    """
    tasks = db.table("tasks")
    notes = db.table("notes")
    return tasks, notes
