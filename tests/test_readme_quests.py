"""The quest links in the README must open: each decodes, and the table lists the quests in order."""

from __future__ import annotations

import re

import reference as ref
from conftest import ROOT

ROWS = re.findall(
    r"^\| (\d+) \| \[([^\]]+)\]\(https://[^#)]*/#([A-Za-z0-9_-]+)\)",
    (ROOT / "README.md").read_text(encoding="utf-8"),
    flags=re.MULTILINE,
)


def test_the_readme_table_lists_quests_one_two_and_three_in_order():
    assert [int(n) for n, _, _ in ROWS] == [1, 2, 3]


def test_every_readme_quest_link_decodes_to_the_quest_it_names():
    for number, title, payload in ROWS:
        quest = ref.decode(payload)
        assert quest["num"] == number, number
        assert quest["title"] == title, number
        assert quest["series"] == "The Order of the Oth", number


def test_quest_three_is_the_vial_of_the_potion_of_lyroth_with_its_introduction():
    quest = ref.decode(ROWS[2][2])
    assert quest["title"] == "The Vial of the Potion of Lyroth"
    assert quest["intro"].startswith("Heroes, I have grave news")
