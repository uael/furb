"""skills, the skills of a chain."""

import json
from pathlib import Path

import pytest

from conftest import of
from furb import engine
from furb.engine import Refused, Text
from furb_monty import _monty
from skills.conftest import extended, index, kitted, skilled, tilded


async def lines(tmp_path: Path) -> list[str]:
  """The lines of the list of the skills of the root of a life that stands in the folder work of tmp_path."""
  got = await engine.rung("close(skills())", on=extended("skills", tmp_path, _monty.skills)[1])
  assert isinstance(got, Text)
  return got.lines


async def test_the_skills_of_a_chain_as_a_text_that_the_chain_reads(tmp_path: Path) -> None:
  """The skills of a chain, as a text that the chain reads: a first line that says how to load and read a skill, then one line for each skill that the World finds, with its name, its marks and what it is for."""
  skilled(tmp_path / "work" / ".furb" / "skills", "brew", "name: brew\ndescription: Make tea.")
  skilled(tmp_path / "work" / ".furb" / "skills", "steep", "name: steep\ndescription: Wait for the leaves.")
  _, root = extended("skills", tmp_path, _monty.skills)
  got = await engine.rung("close(skills())", on=root)
  assert got == Text("skills://", "\n".join(index("brew: Make tea.", "steep: Wait for the leaves.")))


async def test_skills_reads_the_path_skills_on_its_chain(tmp_path: Path) -> None:
  """skills reads the path skills:// on its chain, so it tells the list as every read does."""
  skilled(tmp_path / "work" / ".furb" / "skills", "brew", "name: brew\ndescription: Make tea.")
  _, root = extended("skills", tmp_path, _monty.skills)
  await engine.rung("skills()", on=root)
  skilled(tmp_path / "work" / ".furb" / "skills", "steep", "name: steep\ndescription: Wait for the leaves.")
  await engine.rung("skills()", on=root)
  one, two = "\n".join(index("brew: Make tea.")), "\n".join(index("brew: Make tea.", "steep: Wait for the leaves."))
  assert of(engine.turns(on=root), "read") == [
    f"#read1\nread1_path = 'skills://'\n<s:read1_text>\n{one}</s:read1_text>",
    f"#read2\nread2_path = 'skills://'\n<s:read2_text>\n{two}</s:read2_text>",
  ]


async def test_the_world_answers_skills_with_the_skills_of_the_folders_of_the_chain(tmp_path: Path) -> None:
  """The World answers skills:// with the skills of the folders .furb/skills, .agents/skills and .claude/skills of the working directory of the chain and of each folder above it, nearest first, then of the folder skills of the config directory of the user, then of the folders of the kits of the project in .furb/skills and of each folder that a config turns on, then of the official kits."""
  skilled(tmp_path / "work" / ".furb" / "skills", "a", "description: One.")
  skilled(tmp_path / "work" / ".agents" / "skills", "b", "description: Two.")
  skilled(tmp_path / "work" / ".claude" / "skills", "c", "description: Three.")
  skilled(tmp_path / ".claude" / "skills", "d", "description: Four.")
  skilled(tmp_path / "config" / "skills", "f", "description: Five.")
  kitted(tmp_path / "work" / ".furb" / "skills", "g", 'name = "g"\ndescription = "Six."\nword = "g.py"')
  kitted(tmp_path / "there", "h", 'name = "h"\ndescription = "Seven."\nword = "h.py"')
  (tmp_path / "work" / ".furb" / "config.json").write_text('{"skills": {"h": "../../there/h"}}', encoding="utf-8")
  kitted(tmp_path / "work" / ".furb" / "skills", "memory", 'name = "memory"\ndescription = "Mine."\nword = "m.py"')
  skilled(tmp_path / "work" / "skills", "e", "description: Not a folder of skills.")
  found = ["a: One.", "b: Two.", "c: Three.", "d: Four.", "f: Five.", "g (code): Six.", "h (code): Seven."]
  assert await lines(tmp_path) == index(*found, "memory (code): Mine.")


async def test_a_skill_is_a_folder_that_holds_a_skill_md_file(tmp_path: Path) -> None:
  """A skill is a folder that holds a SKILL.md file, whose frontmatter gives its name and its description, and a skill with no name there takes the name of its folder."""
  skilled(tmp_path / "work" / ".furb" / "skills", "tea", "name: brew\ndescription: Make tea.")
  skilled(tmp_path / "work" / ".furb" / "skills", "steep", "description: Wait for the leaves.")
  (tmp_path / "work" / ".furb" / "skills" / "empty").mkdir()
  (tmp_path / "work" / ".furb" / "skills" / "loose.md").write_text("A file.", encoding="utf-8")
  assert await lines(tmp_path) == index("brew: Make tea.", "steep: Wait for the leaves.")


async def test_a_kit_whose_manifest_names_a_word_has_code(tmp_path: Path) -> None:
  """A kit is a folder that holds a furb.toml file, its manifest, which gives its name and its description, else the SKILL.md file beside it gives its description; a kit whose manifest names a word has code, and its line marks code, then on when the life runs it on the chain, then default when its manifest says default true."""
  kitted(
    tmp_path / "work" / ".furb" / "skills",
    "note",
    'name = "note"\ndescription = "A note."\nword = "note.py"\ndefault = true',
  )
  got = await lines(tmp_path)
  assert [x for x in got if x.startswith(("note ", "skills ", "memory "))] == [
    "memory (code, default): Tells a chain the AGENTS.md or CLAUDE.md files of the project that apply to the files that it reads.",
    "note (code, default): A note.",
    "skills (code, on, default): Lists the skills of the project and of the user, and loads one.",
  ]


async def test_a_name_that_an_earlier_folder_holds_wins(tmp_path: Path) -> None:
  """A name that an earlier folder holds wins, and the lines stand in the order of the names."""
  skilled(tmp_path / "config" / "skills", "brew", "description: Make coffee.")
  skilled(tmp_path / "config" / "skills", "all", "description: Every drink.")
  skilled(tmp_path / ".furb" / "skills", "brew", "description: Make tea.")
  assert await lines(tmp_path) == index("all: Every drink.", "brew: Make tea.")


async def test_a_chain_that_finds_no_skill_in_a_folder_reads_a_list_of_the_official_skills(tmp_path: Path) -> None:
  """A chain that finds no skill in a folder reads a list of the official kits."""
  assert await lines(tmp_path) == index()


async def test_the_world_answers_a_file_of_the_folder_of_a_skill(tmp_path: Path) -> None:
  """The World answers skills:// with a name, a slash and a file with that file of the folder of the skill, and refuses a file that leaves the folder."""
  path = skilled(tmp_path / "work" / ".furb" / "skills", "brew", "name: brew\ndescription: Make tea.")
  (path.parent / "notes.md").write_text("Use hot water.\n", encoding="utf-8")
  _, root = extended("skills", tmp_path, _monty.skills)
  got = await engine.rung('close(read("skills://brew/notes.md", HIDDEN))', on=root)
  assert got == Text("skills://brew/notes.md", "Use hot water.\n")
  carried = Path(__file__).parent.parent.parent / "catchup" / "catchup.py"
  got = await engine.rung('close(read("skills://catchup/catchup.py", HIDDEN))', on=root)
  assert got == Text("skills://catchup/catchup.py", carried.read_text(encoding="utf-8"))
  with pytest.raises(Refused, match=r"The skill brew holds no file \.\./x\."):
    await engine.rung('close(read("skills://brew/../x", HIDDEN))', on=root)
  with pytest.raises(Refused, match=r"The skill catchup holds no file notes\.md\."):
    await engine.rung('close(read("skills://catchup/notes.md", HIDDEN))', on=root)


async def test_the_world_answers_the_name_of_a_skill_with_its_word_or_its_skill_md(tmp_path: Path) -> None:
  """The World answers skills:// and the name of a skill with code with the word that the life last enabled for it, else with the word of its file, and with the SKILL.md file of a skill with no code."""
  folder = kitted(
    tmp_path / "work" / ".furb" / "skills", "note", 'name = "note"\ndescription = "A note."\nword = "note.py"'
  ).parent
  (folder / "note.py").write_text(
    "from furb.engine import Text, read\n\n\ndef note() -> Text:\n  return read('n')\n", encoding="utf-8"
  )
  path = skilled(tmp_path / "work" / ".furb" / "skills", "brew", "name: brew\ndescription: Make tea.")
  _, root = extended("skills", tmp_path, _monty.skills)
  got = await engine.rung('close(read("skills://note", HIDDEN))', on=root)
  assert got == Text("skills://note", "def note() -> Text:\n  return read('n')")
  enabled = [a[4] for a in engine.transcript(on=root) if a[0] == "enable" and a[3] == "skills"]
  assert await engine.rung('close(read("skills://skills", HIDDEN))', on=root) == Text(
    "skills://skills", str(enabled[-1])
  )
  got = await engine.rung('close(read("skills://brew", HIDDEN))', on=root)
  assert got == Text(tilded(path), path.read_text(encoding="utf-8"))


async def test_the_world_answers_settings_with_the_keys_of_a_skill_in_the_configs(tmp_path: Path) -> None:
  """The World answers settings:// and the name of a skill with the JSON object of its keys, each with the value that a config gives, else with the default of the file of keys that its manifest names under config, so its word reads them; settings:// alone gives each key of the configs, and a name that no config gives and no schema names is refused."""
  folder = kitted(
    tmp_path / "work" / ".furb" / "skills",
    "note",
    'name = "note"\ndescription = "A note."\nword = "note.py"\nconfig = "keys.json"',
  ).parent
  (folder / "note.py").write_text("def note() -> None:\n  pass\n", encoding="utf-8")
  keys = {"folder": {"type": "string", "default": "notes"}, "depth": {"type": "integer", "default": 2}}
  (folder / "keys.json").write_text(json.dumps({"properties": keys}), encoding="utf-8")
  (tmp_path / "work" / ".furb" / "config.json").write_text(
    json.dumps({"scratch_days": 3, "note": {"folder": "journal"}}), encoding="utf-8"
  )
  skilled(tmp_path / "work" / ".furb" / "skills", "brew", "name: brew\ndescription: Make tea.")
  _, root = extended("skills", tmp_path, _monty.skills)
  got = await engine.rung('import json\nclose(json.loads(read("settings://note", HIDDEN).content))', on=root)
  assert got == {"folder": "journal", "depth": 2}
  assert await engine.rung('close(read("settings://brew", HIDDEN).content)', on=root) == "{}"
  got = await engine.rung('close(read("settings://", HIDDEN))', on=root)
  assert isinstance(got, Text)
  assert got.path == "settings://"
  assert json.loads(got.content)["scratch_days"] == 3
  with pytest.raises(Refused, match=r"No config gives settings://none, and no schema names it\."):
    await engine.rung('close(read("settings://none", HIDDEN))', on=root)


async def test_a_write_of_a_skill_writes_its_word_in_the_project(tmp_path: Path) -> None:
  """A write of skills:// and the name of a skill with code writes the word in its folder in .furb/skills of the project, after a copy of its folder there when it stands elsewhere, and keeps the imports of furb at the top of its file."""
  folder = kitted(
    tmp_path / "config" / "skills", "note", 'name = "note"\ndescription = "A note."\nword = "note.py"'
  ).parent
  (folder / "note.py").write_text(
    "from furb.engine import read\n\n\ndef note():\n  return read('n')\n", encoding="utf-8"
  )
  _, root = extended("skills", tmp_path, _monty.skills)
  await engine.rung('write(Text("skills://note", "def note():\\n  return 2"))', on=root)
  there = tmp_path / "work" / ".furb" / "skills" / "note"
  assert (there / "note.py").read_text(
    encoding="utf-8"
  ) == "from furb.engine import read\n\n\ndef note():\n  return 2\n"
  assert (there / "furb.toml").read_text(encoding="utf-8") == (folder / "furb.toml").read_text(encoding="utf-8")
  assert "return read('n')" in (folder / "note.py").read_text(encoding="utf-8"), (
    "the folder that stands elsewhere stays"
  )
  await engine.rung('write(Text("skills://web", "X = 1"))', on=root)
  web = tmp_path / "work" / ".furb" / "skills" / "web"
  assert sorted(x.name for x in web.iterdir()) == ["furb.toml", "process.py", "web.py", "web.pyi"]
  assert (web / "web.py").read_text(encoding="utf-8").endswith("\n\n\nX = 1\n")
  assert (web / "web.py").read_text(encoding="utf-8").startswith("from furb.engine import ")
  skilled(tmp_path / "config" / "skills", "plain", "name: plain\ndescription: No code.")
  with pytest.raises(Refused, match=r"The skill plain has no code to write\."):
    await engine.rung('close(write(Text("skills://plain", "X = 1")))', on=root)


async def test_a_write_of_a_skill_that_the_life_runs_reloads_it(tmp_path: Path) -> None:
  """When the life runs the skill that a write of skills:// writes, the World enables it again with the new word, and each chain plays the definitions that changed."""
  folder = kitted(
    tmp_path / "work" / ".furb" / "skills", "note", 'name = "note"\ndescription = "A note."\nword = "note.py"'
  ).parent
  (folder / "note.py").write_text("def note() -> int:\n  return 1\n", encoding="utf-8")
  _, root = extended("skills", tmp_path, _monty.skills)
  await engine.rung('await skill("note")', on=root)
  assert await engine.rung("close(note())", on=root) == 1
  await engine.rung('write(Text("skills://note", "def note() -> int:\\n  return 2"))', on=root)
  assert [a[4] for a in engine.transcript(on=root) if a[0] == "enable" and a[3] == "note"] == [
    "def note() -> int:\n  return 1",
    "def note() -> int:\n  return 2",
  ]
  assert await engine.rung("close(note())", on=root) == 2


async def test_a_refused_write_of_a_skill_changes_no_file_and_a_good_one_replaces_it(tmp_path: Path) -> None:
  """A write of skills:// and the name of a skill whose word binds at its top a name of the engine, or a name that another skill that the life runs binds and that the manifest of the one that plays last does not give under replaces, is refused with that finding and changes no file, and no copy of the folder of the skill stands."""
  head = 'name = "{0}"\ndescription = "A note."\nword = "{0}.py"'
  original = "from furb.engine import read\n\n\ndef note():\n  return read('n')\n"
  folder = kitted(tmp_path / "config" / "skills", "note", head.format("note")).parent
  (folder / "note.py").write_text(original, encoding="utf-8")
  mine = kitted(tmp_path / "work" / ".furb" / "skills", "mine", head.format("mine")).parent
  (mine / "mine.py").write_text(original, encoding="utf-8")
  _, root = extended("skills", tmp_path, _monty.skills)
  refused = r"The word (note|mine)\.py binds filled of the engine at its top"
  for name in ("note", "mine"):
    with pytest.raises(Refused, match=refused):
      await engine.rung(f'close(write(Text("skills://{name}", "def filled():\\n  return 2")))', on=root)
    with pytest.raises(Refused, match=rf"The kit {name} binds listed, which the kit skills binds too"):
      await engine.rung(f'close(write(Text("skills://{name}", "def listed():\\n  return 2")))', on=root)
  assert not (tmp_path / "work" / ".furb" / "skills" / "note").exists()
  assert (folder / "note.py").read_text(encoding="utf-8") == original
  assert (mine / "mine.py").read_text(encoding="utf-8") == original
  await engine.rung('write(Text("skills://mine", "def noted():\\n  return 2"))', on=root)
  assert (mine / "mine.py").read_text(
    encoding="utf-8"
  ) == "from furb.engine import read\n\n\ndef noted():\n  return 2\n"
