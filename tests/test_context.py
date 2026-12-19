from assistant.context import ContextManager, estimate_tokens


class FakeGateway:
    def chat_completion(self, messages, model=None, tools=None, temperature=0.2):
        return {"choices": [{"message": {"content": "Краткое резюме диалога."}}]}


def test_safe_split_always_starts_on_user():
    ctx = ContextManager(FakeGateway(), max_context_tokens=1000, keep_recent_messages=3)
    non_system = [
        {"role": "user", "content": "1"},
        {"role": "assistant", "content": None, "tool_calls": [{"id": "1"}]},
        {"role": "tool", "tool_call_id": "1", "name": "t", "content": "ok"},
        {"role": "assistant", "content": "done"},
        {"role": "user", "content": "2"},
        {"role": "assistant", "content": None, "tool_calls": [{"id": "2"}]},
        {"role": "tool", "tool_call_id": "2", "name": "t", "content": "ok2"},
    ]
    split_idx = ctx._find_safe_split_index(non_system)
    assert non_system[split_idx]["role"] == "user"


def test_compaction_preserves_system_and_recent_user():
    ctx = ContextManager(FakeGateway(), max_context_tokens=200, keep_recent_messages=2)
    messages = [
        {"role": "system", "content": "base"},
        {"role": "user", "content": "old question " * 20},
        {"role": "assistant", "content": "old answer " * 20},
        {"role": "user", "content": "recent question"},
        {"role": "assistant", "content": "recent answer"},
    ]
    assert estimate_tokens(messages) > 50
    compacted = ctx.compact(messages)
    non_sys = [m for m in compacted if m["role"] != "system"]
    assert non_sys[0]["role"] == "user"
    assert any("Сжатый контекст" in m["content"] for m in compacted if m["role"] == "system")
