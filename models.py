"""Task and Note data operations.

All database interactions live here. The CLI layer calls these
functions and never touches TinyDB directly.
"""

import re
from datetime import datetime

from tinydb import Query
from tinydb.table import Table
from tinydb.database import Document


# ---------------------------------------------------------------------------
# Tasks
# ---------------------------------------------------------------------------

def add_task(tasks: Table, title: str) -> int:
    """Insert a new task and return its doc_id.

    Args:
        tasks: The tasks TinyDB table.
        title: The task title provided by the user.

    Returns:
        The doc_id assigned by TinyDB.
    """
    doc_id = tasks.insert({
        "title": title,
        "done": False,
        "created_at": datetime.now().isoformat(),
    })
    return doc_id


def get_all_tasks(tasks: Table) -> list[Document]:
    """Return all tasks, sorted by doc_id (insertion order).

    Args:
        tasks: The tasks TinyDB table.

    Returns:
        A list of TinyDB Document objects.
    """
    return sorted(tasks.all(), key=lambda t: t.doc_id)


def get_pending_tasks(tasks: Table) -> list[Document]:
    """Return only tasks that are not yet marked as done.

    Args:
        tasks: The tasks TinyDB table.

    Returns:
        A list of pending TinyDB Document objects.
    """
    Task = Query()
    return sorted(tasks.search(Task.done == False), key=lambda t: t.doc_id)  # noqa: E712


def get_done_tasks(tasks: Table) -> list[Document]:
    """Return only completed tasks.

    Args:
        tasks: The tasks TinyDB table.

    Returns:
        A list of completed TinyDB Document objects.
    """
    Task = Query()
    return sorted(tasks.search(Task.done == True), key=lambda t: t.doc_id)  # noqa: E712


def search_tasks(tasks: Table, keyword: str) -> list[Document]:
    """Search tasks by keyword (case-insensitive regex match on title).

    Args:
        tasks: The tasks TinyDB table.
        keyword: The search term.

    Returns:
        A list of matching TinyDB Document objects.
    """
    Task = Query()
    return tasks.search(Task.title.matches(f".*{re.escape(keyword)}.*", flags=re.IGNORECASE))


def get_task(tasks: Table, task_id: int) -> Document | None:
    """Fetch a single task by its doc_id.

    Args:
        tasks: The tasks TinyDB table.
        task_id: The TinyDB doc_id of the task.

    Returns:
        The Document if found, None otherwise.
    """
    return tasks.get(doc_id=task_id)


def mark_done(tasks: Table, task_id: int) -> bool:
    """Mark a task as done.

    Args:
        tasks: The tasks TinyDB table.
        task_id: The TinyDB doc_id of the task to mark as done.

    Returns:
        True if the task was found and updated, False otherwise.
    """
    if tasks.get(doc_id=task_id) is None:
        return False
    tasks.update({"done": True}, doc_ids=[task_id])
    return True


def mark_pending(tasks: Table, task_id: int) -> bool:
    """Reopen a completed task by marking it as pending.

    Args:
        tasks: The tasks TinyDB table.
        task_id: The TinyDB doc_id of the task to reopen.

    Returns:
        True if the task was found and updated, False otherwise.
    """
    if tasks.get(doc_id=task_id) is None:
        return False
    tasks.update({"done": False}, doc_ids=[task_id])
    return True


def delete_task(tasks: Table, notes: Table, task_id: int) -> bool:
    """Delete a task and all its associated notes.

    TinyDB has no foreign key enforcement, so the cascade is handled
    explicitly here: notes linked to the task are removed first.

    Args:
        tasks: The tasks TinyDB table.
        notes: The notes TinyDB table.
        task_id: The TinyDB doc_id of the task to delete.

    Returns:
        True if the task was found and deleted, False otherwise.
    """
    if tasks.get(doc_id=task_id) is None:
        return False

    # Cascade: remove all notes linked to this task
    Note = Query()
    notes.remove(Note.task_id == task_id)

    tasks.remove(doc_ids=[task_id])
    return True


def upsert_task(tasks: Table, title: str) -> int:
    """Insert a task if it does not exist, or update it if it does.

    Matches on title. Useful for syncing tasks from an external source
    without creating duplicates.

    Args:
        tasks: The tasks TinyDB table.
        title: The task title to upsert.

    Returns:
        The doc_id of the inserted or updated document.
    """
    Task = Query()
    doc_ids = tasks.upsert(
        {"title": title, "done": False, "created_at": datetime.now().isoformat()},
        Task.title == title,
    )
    return doc_ids[0]


# ---------------------------------------------------------------------------
# Notes
# ---------------------------------------------------------------------------

def add_note(notes: Table, task_id: int, text: str) -> int:
    """Attach a note to a task.

    Notes use task_id to reference the parent task. TinyDB does not
    enforce this relationship — the application is responsible for
    ensuring the task exists before inserting a note.

    Args:
        notes: The notes TinyDB table.
        task_id: The doc_id of the parent task.
        text: The note content.

    Returns:
        The doc_id of the new note.
    """
    return notes.insert({
        "task_id": task_id,
        "text": text,
        "created_at": datetime.now().isoformat(),
    })


def get_notes_for_task(notes: Table, task_id: int) -> list[Document]:
    """Retrieve all notes attached to a task.

    Args:
        notes: The notes TinyDB table.
        task_id: The doc_id of the parent task.

    Returns:
        A list of Note Documents, sorted by insertion order.
    """
    Note = Query()
    return sorted(
        notes.search(Note.task_id == task_id),
        key=lambda n: n.doc_id,
    )
