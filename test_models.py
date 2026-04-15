"""Tests for task and note model operations."""

import pytest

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
    upsert_task,
)


# ---------------------------------------------------------------------------
# add_task
# ---------------------------------------------------------------------------

class TestAddTask:
    def test_returns_doc_id(self, tasks):
        doc_id = add_task(tasks, "Write tests")
        assert isinstance(doc_id, int)
        assert doc_id >= 1

    def test_task_stored_correctly(self, tasks):
        doc_id = add_task(tasks, "Write tests")
        task = tasks.get(doc_id=doc_id)
        assert task["title"] == "Write tests"
        assert task["done"] is False
        assert "created_at" in task

    def test_multiple_tasks_have_unique_ids(self, tasks):
        id1 = add_task(tasks, "Task one")
        id2 = add_task(tasks, "Task two")
        assert id1 != id2


# ---------------------------------------------------------------------------
# get_all_tasks / get_pending_tasks / get_done_tasks
# ---------------------------------------------------------------------------

class TestGetTasks:
    def test_get_all_tasks_returns_all(self, tasks):
        add_task(tasks, "Task one")
        add_task(tasks, "Task two")
        assert len(get_all_tasks(tasks)) == 2

    def test_get_pending_excludes_done(self, tasks):
        id1 = add_task(tasks, "Pending task")
        id2 = add_task(tasks, "Done task")
        mark_done(tasks, id2)

        pending = get_pending_tasks(tasks)
        assert len(pending) == 1
        assert pending[0]["title"] == "Pending task"

    def test_get_done_excludes_pending(self, tasks):
        id1 = add_task(tasks, "Pending task")
        id2 = add_task(tasks, "Done task")
        mark_done(tasks, id2)

        done = get_done_tasks(tasks)
        assert len(done) == 1
        assert done[0]["title"] == "Done task"

    def test_empty_table_returns_empty_list(self, tasks):
        assert get_all_tasks(tasks) == []


# ---------------------------------------------------------------------------
# search_tasks
# ---------------------------------------------------------------------------

class TestSearchTasks:
    def test_finds_matching_task(self, tasks):
        add_task(tasks, "Write TinyDB article")
        add_task(tasks, "Deploy staging server")
        results = search_tasks(tasks, "tinydb")
        assert len(results) == 1
        assert results[0]["title"] == "Write TinyDB article"

    def test_case_insensitive(self, tasks):
        add_task(tasks, "Write TinyDB article")
        results = search_tasks(tasks, "TINYDB")
        assert len(results) == 1

    def test_no_match_returns_empty(self, tasks):
        add_task(tasks, "Deploy staging server")
        results = search_tasks(tasks, "tinydb")
        assert results == []

    def test_partial_match(self, tasks):
        add_task(tasks, "Write TinyDB article")
        results = search_tasks(tasks, "article")
        assert len(results) == 1


# ---------------------------------------------------------------------------
# get_task
# ---------------------------------------------------------------------------

class TestGetTask:
    def test_returns_task_by_id(self, tasks):
        doc_id = add_task(tasks, "My task")
        task = get_task(tasks, doc_id)
        assert task is not None
        assert task["title"] == "My task"

    def test_returns_none_for_missing_id(self, tasks):
        assert get_task(tasks, 999) is None


# ---------------------------------------------------------------------------
# mark_done / mark_pending
# ---------------------------------------------------------------------------

class TestMarkDone:
    def test_marks_task_done(self, tasks):
        doc_id = add_task(tasks, "Finish article")
        assert mark_done(tasks, doc_id) is True
        assert tasks.get(doc_id=doc_id)["done"] is True

    def test_returns_false_for_missing_task(self, tasks):
        assert mark_done(tasks, 999) is False


class TestMarkPending:
    def test_reopens_done_task(self, tasks):
        doc_id = add_task(tasks, "Finish article")
        mark_done(tasks, doc_id)
        assert mark_pending(tasks, doc_id) is True
        assert tasks.get(doc_id=doc_id)["done"] is False

    def test_returns_false_for_missing_task(self, tasks):
        assert mark_pending(tasks, 999) is False


# ---------------------------------------------------------------------------
# delete_task
# ---------------------------------------------------------------------------

class TestDeleteTask:
    def test_deletes_task(self, tasks, notes):
        doc_id = add_task(tasks, "Task to delete")
        assert delete_task(tasks, notes, doc_id) is True
        assert get_task(tasks, doc_id) is None

    def test_cascades_to_notes(self, tasks, notes):
        doc_id = add_task(tasks, "Task with notes")
        add_note(notes, doc_id, "Note one")
        add_note(notes, doc_id, "Note two")

        delete_task(tasks, notes, doc_id)

        remaining = get_notes_for_task(notes, doc_id)
        assert remaining == []

    def test_only_deletes_linked_notes(self, tasks, notes):
        id1 = add_task(tasks, "Task one")
        id2 = add_task(tasks, "Task two")
        add_note(notes, id1, "Note for task one")
        add_note(notes, id2, "Note for task two")

        delete_task(tasks, notes, id1)

        assert get_notes_for_task(notes, id2) != []

    def test_returns_false_for_missing_task(self, tasks, notes):
        assert delete_task(tasks, notes, 999) is False


# ---------------------------------------------------------------------------
# upsert_task
# ---------------------------------------------------------------------------

class TestUpsertTask:
    def test_inserts_when_not_present(self, tasks):
        doc_id = upsert_task(tasks, "New task")
        assert get_task(tasks, doc_id) is not None

    def test_updates_when_title_exists(self, tasks):
        id1 = add_task(tasks, "Existing task")
        mark_done(tasks, id1)

        upsert_task(tasks, "Existing task")

        # Should still be one document, now reset to pending
        all_tasks = get_all_tasks(tasks)
        assert len(all_tasks) == 1
        assert all_tasks[0]["done"] is False


# ---------------------------------------------------------------------------
# Notes
# ---------------------------------------------------------------------------

class TestNotes:
    def test_add_note_returns_doc_id(self, tasks, notes):
        task_id = add_task(tasks, "Task with notes")
        note_id = add_note(notes, task_id, "Remember to check docs")
        assert isinstance(note_id, int)

    def test_get_notes_for_task(self, tasks, notes):
        task_id = add_task(tasks, "Task with notes")
        add_note(notes, task_id, "First note")
        add_note(notes, task_id, "Second note")

        task_notes = get_notes_for_task(notes, task_id)
        assert len(task_notes) == 2
        assert task_notes[0]["text"] == "First note"

    def test_notes_isolated_per_task(self, tasks, notes):
        id1 = add_task(tasks, "Task one")
        id2 = add_task(tasks, "Task two")
        add_note(notes, id1, "Note for task one")

        assert get_notes_for_task(notes, id2) == []
