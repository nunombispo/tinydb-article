"""CLI entry point for the task manager.

Commands
--------
add       Add a new task
list      List tasks (pending by default)
done      Mark a task as done
reopen    Reopen a completed task
delete    Delete a task and its notes
search    Search tasks by keyword
note      Add a note to a task
notes     Show notes for a task
"""

from typing import Annotated, Optional

import typer

from db import get_db, get_tables
from display import (
    print_error,
    print_info,
    print_notes,
    print_success,
    print_tasks,
)
from models import (
    add_note,
    add_task,
    delete_task,
    get_all_tasks,
    get_done_tasks,
    get_notes_for_task,
    get_pending_tasks,
    get_task,
    mark_done,
    mark_pending,
    search_tasks,
)

app = typer.Typer(
    name="tasks",
    help="A minimal task manager powered by TinyDB.",
    no_args_is_help=True,
)


def _open_db():
    """Open the database and return (db, tasks_table, notes_table)."""
    db = get_db()
    tasks, notes = get_tables(db)
    return db, tasks, notes


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

@app.command()
def add(
    title: Annotated[str, typer.Argument(help="Task title")],
) -> None:
    """Add a new task."""
    db, tasks, notes = _open_db()
    with db:
        doc_id = add_task(tasks, title)
    print_success(f"Task added (id={doc_id}): {title}")


@app.command(name="list")
def list_tasks(
    all_tasks: Annotated[bool, typer.Option("--all", "-a", help="Show all tasks including completed")] = False,
    done: Annotated[bool, typer.Option("--done", "-d", help="Show only completed tasks")] = False,
) -> None:
    """List tasks. Shows pending tasks by default."""
    db, tasks, notes = _open_db()
    with db:
        if all_tasks:
            result = get_all_tasks(tasks)
            title = "All Tasks"
        elif done:
            result = get_done_tasks(tasks)
            title = "Completed Tasks"
        else:
            result = get_pending_tasks(tasks)
            title = "Pending Tasks"

    print_tasks(result, title=title)


@app.command()
def done(
    task_id: Annotated[int, typer.Argument(help="Task ID to mark as done")],
) -> None:
    """Mark a task as done."""
    db, tasks, notes = _open_db()
    with db:
        success = mark_done(tasks, task_id)

    if success:
        print_success(f"Task {task_id} marked as done.")
    else:
        print_error(f"Task {task_id} not found.")
        raise typer.Exit(code=1)


@app.command()
def reopen(
    task_id: Annotated[int, typer.Argument(help="Task ID to reopen")],
) -> None:
    """Reopen a completed task."""
    db, tasks, notes = _open_db()
    with db:
        success = mark_pending(tasks, task_id)

    if success:
        print_success(f"Task {task_id} reopened.")
    else:
        print_error(f"Task {task_id} not found.")
        raise typer.Exit(code=1)


@app.command()
def delete(
    task_id: Annotated[int, typer.Argument(help="Task ID to delete")],
    confirm: Annotated[bool, typer.Option("--yes", "-y", help="Skip confirmation prompt")] = False,
) -> None:
    """Delete a task and all its notes."""
    if not confirm:
        typer.confirm(f"Delete task {task_id} and all its notes?", abort=True)

    db, tasks, notes = _open_db()
    with db:
        success = delete_task(tasks, notes, task_id)

    if success:
        print_success(f"Task {task_id} deleted.")
    else:
        print_error(f"Task {task_id} not found.")
        raise typer.Exit(code=1)


@app.command()
def search(
    keyword: Annotated[str, typer.Argument(help="Keyword to search for in task titles")],
) -> None:
    """Search tasks by keyword (case-insensitive)."""
    db, tasks, notes = _open_db()
    with db:
        results = search_tasks(tasks, keyword)

    print_tasks(results, title=f'Search results for "{keyword}"')


@app.command()
def note(
    task_id: Annotated[int, typer.Argument(help="Task ID to attach the note to")],
    text: Annotated[str, typer.Argument(help="Note text")],
) -> None:
    """Add a note to a task."""
    db, tasks, notes = _open_db()
    with db:
        task = get_task(tasks, task_id)
        if task is None:
            print_error(f"Task {task_id} not found.")
            raise typer.Exit(code=1)
        note_id = add_note(notes, task_id, text)

    print_success(f"Note added (id={note_id}) to task {task_id}.")


@app.command()
def notes(
    task_id: Annotated[int, typer.Argument(help="Task ID to show notes for")],
) -> None:
    """Show all notes attached to a task."""
    db, tasks, notes_table = _open_db()
    with db:
        task = get_task(tasks, task_id)
        if task is None:
            print_error(f"Task {task_id} not found.")
            raise typer.Exit(code=1)
        task_notes = get_notes_for_task(notes_table, task_id)

    print_info(f"Notes for task {task_id}: {task['title']}")
    print_notes(task_notes)
