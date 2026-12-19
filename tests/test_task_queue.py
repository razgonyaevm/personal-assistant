from assistant.task_queue import TaskQueue


def test_queue_priority_and_notifications(tmp_path):
    q = TaskQueue(tmp_path / "test.db")
    bg_id = q.enqueue("background job", kind="background", channel="cli")
    chat_id = q.enqueue("chat message", kind="chat", channel="telegram")

    # Чат должен выбираться раньше фоновой задачи
    first = q.claim_next()
    assert first is not None and first["id"] == chat_id
    q.complete(chat_id, "done chat")

    second = q.claim_next()
    assert second is not None and second["id"] == bg_id
    q.complete(bg_id, "done bg")

    assert q.get(bg_id)["status"] == "done"

    q.push_notification("reminder", "Пора на пару")
    assert len(q.pop_notifications_for("cli")) == 1
    assert len(q.pop_notifications_for("cli")) == 0
    assert len(q.pop_notifications_for("telegram")) == 1
