import json

from assistant.tools import ToolRegistry


def test_register_and_execute_success():
    reg = ToolRegistry()
    reg.register(
        name="add",
        description="Сложение",
        parameters={
            "type": "object",
            "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}},
            "required": ["a", "b"],
        },
        handler=lambda a, b: {"sum": a + b},
    )

    schemas = reg.schemas()
    assert len(schemas) == 1
    assert schemas[0]["function"]["name"] == "add"

    res = json.loads(reg.execute("add", '{"a": 2, "b": 5}'))
    assert res == {"sum": 7}


def test_execute_unknown_tool_and_bad_args():
    reg = ToolRegistry()
    unknown = json.loads(reg.execute("missing_tool", "{}"))
    assert "error" in unknown

    reg.register("echo", "Echo", {"type": "object", "properties": {}}, lambda x: x)
    bad = json.loads(reg.execute("echo", "[]"))
    assert "error" in bad
