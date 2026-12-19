import pytest

from assistant.fs_tools import WorkspaceFS


def test_workspace_read_write_edit_tree(tmp_path):
    fs = WorkspaceFS(tmp_path)
    write_res = fs.write_file("notes/hello.txt", "line1\nline2\nline3")
    assert write_res["status"] == "ok"

    read_res = fs.read_file("notes/hello.txt", start_line=2, end_line=3)
    assert "2 | line2" in read_res
    assert "3 | line3" in read_res

    edit_res = fs.edit_file("notes/hello.txt", "line2", "updated_line2")
    assert edit_res["replaced"] == 1
    assert "updated_line2" in fs.read_file("notes/hello.txt")

    tree = fs.list_directory(".")
    assert "notes/" in tree
    assert "hello.txt" in tree


def test_path_traversal_blocked(tmp_path):
    fs = WorkspaceFS(tmp_path)
    with pytest.raises(PermissionError):
        fs.resolve_safe("../../etc/passwd")
