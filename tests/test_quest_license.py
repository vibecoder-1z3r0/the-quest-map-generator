"""The example quests are the author's own work and are not under the MIT License (README, showcase, guide)."""

from __future__ import annotations

import re

from conftest import ROOT


def text(path: str) -> str:
    return " ".join((ROOT / path).read_text(encoding="utf-8").split())


def readme_section(title: str) -> str:
    body = (ROOT / "README.md").read_text(encoding="utf-8")
    match = re.search(
        rf"^## {re.escape(title)}\n(.*?)(?=^## |\Z)", body, flags=re.MULTILINE | re.DOTALL
    )
    assert match, f"README has no '## {title}' section"
    return " ".join(match.group(1).split())


def test_the_readme_has_a_quest_license_section_in_the_authors_name():
    section = readme_section("Quest license")
    assert "© 2026 Andrew Potozniak" in section
    assert "all quests" in section.lower() and "quest text" in section.lower()
    assert "The MIT License does not apply to them" in section


def test_the_quest_license_allows_playing_printing_and_sharing_links():
    section = readme_section("Quest license")
    assert "open, play and print" in section and "non-commercial" in section
    assert "share the links" in section


def test_the_quest_license_forbids_books_and_collections_without_permission():
    section = readme_section("Quest license")
    assert "book or collection" in section and "in print or digitally" in section
    assert "whether sold or free" in section
    assert "without the author's prior written permission" in section


def test_the_quest_license_says_your_own_quests_stay_yours_and_points_back_at_the_owners():
    section = readme_section("Quest license")
    assert "Quests you make with this tool belong to you" in section
    assert "claims no rights in them" in section
    assert "HeroQuest" in section and "belong to their owners" in section


def test_the_quest_table_and_the_license_section_point_at_the_quest_license():
    assert "Quest license" in text("README.md").split("## Quest license")[0].split("## Notice")[0]
    assert "not the example quests" in readme_section("License")
    assert (
        "MIT License covers the code and, to the extent any copyright exists in it, the AI-assisted artwork"
        in readme_section("License")
    )


def test_the_showcase_folder_carries_its_own_notice():
    notice = text("docs/showcase/NOTICE.md")
    assert "© 2026 Andrew Potozniak" in notice
    assert "not under the MIT License" in notice
    assert "README" in notice and "Quest license" in notice


def test_the_agent_guide_keeps_the_quest_notice_in_place():
    guide = text("AGENTS.md")
    assert "Andrew Potozniak" in guide and "Quest license" in guide
    assert "never remove" in guide.lower() or "do not remove" in guide.lower()


def test_the_notices_do_not_claim_an_earlier_intent_about_the_quests_they_only_set_the_terms():
    sentence = (
        "Earlier notices spoke only of the code and the artwork and said nothing about the quests; "
        "this section sets their terms."
    )
    assert sentence in readme_section("Quest license")
    assert sentence in text("docs/showcase/NOTICE.md")
    assert sentence in text("AGENTS.md")
    for name in ("README.md", "docs/showcase/NOTICE.md", "AGENTS.md"):
        assert "always meant" not in text(name), name  # no claim about what was meant before
        assert "not a change" not in text(name), name
