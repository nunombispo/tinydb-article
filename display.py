"""Rich display helpers for tasks and notes."""

from tinydb.database import Document
from rich.console import Console
from rich.table import Table
from rich import print as rprint

console = Console()


def task_table(tasks: list[Document], title: str = "Tasks") -> Table:
    """Build a Rich Table from a list of task Documents.

    Args:
        tasks: List of TinyDB Document objects representing tasks.
        title: The table title shown in the header.

    Returns:
        A Rich Table ready to print.
    """
    table = Table(title=title, show_lines=True)
    table.add_column("ID", style="dim", width=5, justify="right")
    table.add_column("Title", style="bold")
    table.add_column("Status", width=10, justify="center")
    table.add_column("Created", style="dim")

    for task in tasks:
        status = "[green]✓ done[/green]" if task["done"] else "[yellow]pending[/yellow]"
        created = task["created_at"][:10]  # date portion only
        table.add_row(str(task.doc_id), task["title"], status, created)

    return table


def print_tasks(tasks: list[Document], title: str = "Tasks") -> None:
    """Print a task list to the console.

    Args:
        tasks: List of TinyDB Document objects representing tasks.
        title: The table title.
    """
    if not tasks:
        rprint("[dim]No tasks found.[/dim]")
        return
    console.print(task_table(tasks, title=title))


def print_notes(notes: list[Document]) -> None:
    """Print notes attached to a task.

    Args:
        notes: List of TinyDB Document objects representing notes.
    """
    if not notes:
        rprint("[dim]No notes for this task.[/dim]")
        return

    for note in notes:
        created = note["created_at"][:10]
        rprint(f"  [dim]{created}[/dim]  {note['text']}")


def print_success(message: str) -> None:
    rprint(f"[green]✓[/green] {message}")


def print_error(message: str) -> None:
    rprint(f"[red]✗[/red] {message}")


def print_info(message: str) -> None:
    rprint(f"[blue]ℹ[/blue] {message}")
