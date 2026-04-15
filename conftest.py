"""Shared pytest fixtures.

All tests use MemoryStorage so no files are created on disk.
Switching to MemoryStorage requires changing a single line in get_db() —
this demonstrates TinyDB's decoupled storage backend in practice.
"""

import pytest
from tinydb import TinyDB
from tinydb.storages import MemoryStorage

from db import get_tables


@pytest.fixture
def db():
    """An in-memory TinyDB instance, fresh for each test."""
    return TinyDB(storage=MemoryStorage)


@pytest.fixture
def tables(db):
    """Return (tasks, notes) tables from the in-memory database."""
    return get_tables(db)


@pytest.fixture
def tasks(tables):
    tasks_table, _ = tables
    return tasks_table


@pytest.fixture
def notes(tables):
    _, notes_table = tables
    return notes_table
