from assistant.standards import build_standards_prompt, discover_skills, load_agents_instructions
from assistant.telegram_bot import _markdown_to_telegram_html


def test_agents_and_skills_discovery(tmp_path):
    (tmp_path / "AGENTS.md").write_text("Всегда пиши тесты.", encoding="utf-8")
    skill_dir = tmp_path / "skills" / "demo-skill"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(
        "---\nname: demo-skill\ndescription: Демо навык\n---\nИнструкция.",
        encoding="utf-8",
    )

    agents = load_agents_instructions(tmp_path)
    assert "Всегда пиши тесты." in agents

    skills = discover_skills(tmp_path / "skills")
    assert "demo-skill" in skills
    prompt = build_standards_prompt(tmp_path, skills)
    assert "demo-skill" in prompt


def test_markdown_to_telegram_html():
    md = "### Заголовок\n* **Важно**: файл `my_file.py` и [ссылка](https://example.com)"
    html_out = _markdown_to_telegram_html(md)
    assert "<b>Заголовок</b>" in html_out
    assert "<b>Важно</b>" in html_out
    assert "<code>my_file.py</code>" in html_out
    assert '<a href="https://example.com">ссылка</a>' in html_out
