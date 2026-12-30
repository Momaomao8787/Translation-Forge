from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

from core.field_collect import collect_fields

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "source_mod" / "Defs"


def _load_def(defs_file: str, def_name: str) -> ET.Element:
    tree = ET.parse(FIXTURES / defs_file)
    for node in tree.getroot():
        dn = node.find("defName")
        if dn is not None and dn.text == def_name:
            return node
    raise AssertionError(f"{def_name} not in {defs_file}")


def test_collect_nested_weapon():
    fields = collect_fields(_load_def("NestedWeapon.xml", "NestedGun"))
    assert fields["label"] == "Nested Gun"
    assert fields["tools.stock.label"] == "stock"
    assert fields["verbs.Verb_Shoot.label"] == "Nested Gun"


def test_collect_nested_comp():
    fields = collect_fields(_load_def("NestedComp.xml", "NestedBeacon"))
    assert fields["comps.CompRefuelable.fuelLabel"] == "Wood left"


def test_collect_thought_stages():
    fields = collect_fields(_load_def("NestedThought.xml", "NestedThought"))
    assert fields["stages.0.label"] == "soaking wet"
    assert fields["stages.1.description"] == "spoils of war."


def test_collect_indexed_text_lists():
    fields = collect_fields(_load_def("IndexedTextLists.xml", "TestNamer"))
    assert fields["rulePack.rulesStrings.0"] == "r_name->test name [subject]"
    assert fields["rulePack.rulesStrings.1"] == "test_prefix->【測試前綴】"
    # 空 li 不收，但索引照走
    assert "rulePack.rulesStrings.2" not in fields
    assert fields["rulePack.rulesStrings.3"] == "test_ending->收尾句子"


def test_collect_root_level_rulesStrings():
    fields = collect_fields(_load_def("IndexedTextLists.xml", "TestQuest"))
    assert fields["rulesStrings.0"] == "questName->一紙委託"
    assert fields["rulesStrings.1"] == "questDescription->前往據點"


def test_collect_stringList():
    fields = collect_fields(_load_def("IndexedTextLists.xml", "TestStringListHolder"))
    assert fields["stringList.0"] == "first line"
    assert fields["stringList.1"] == "second line"


def test_include_reference_not_collected():
    fields = collect_fields(_load_def("IndexedTextLists.xml", "TestIncludeOnly"))
    assert fields == {}


def test_mixed_include_and_rulesStrings():
    fields = collect_fields(_load_def("IndexedTextLists.xml", "TestMixed"))
    assert fields == {"rulePack.rulesStrings.0": "extra_rule->額外規則"}
