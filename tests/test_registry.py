import pytest

from student_registration import RegistrationError


def test_register_ok(registry, valid):
    student = registry.register(**valid)
    assert student["email"] == "aigerim@enu.kz"
    assert len(registry) == 1


def test_register_age_lower_boundary(registry, valid):
    valid["age"] = 16
    assert registry.register(**valid)["age"] == 16


@pytest.mark.parametrize("field,value", [
    ("name", "123"), ("age", 15), ("email", "bad"), ("phone", "123"), ("group", "IS-99"),
])
def test_register_invalid_field(registry, valid, field, value):
    valid[field] = value
    with pytest.raises(RegistrationError):
        registry.register(**valid)
    assert len(registry) == 0


def test_duplicate_email_case_insensitive(registry, valid):
    registry.register(**valid)
    valid["email"] = "AIGERIM@enu.kz"
    with pytest.raises(RegistrationError):
        registry.register(**valid)


def test_get_and_delete(registry, valid):
    registry.register(**valid)
    assert registry.get("AIGERIM@enu.kz")["name"] == "Айгерім Серікова"
    assert registry.delete("aigerim@enu.kz") is True
    assert registry.get("aigerim@enu.kz") is None
    assert registry.delete("aigerim@enu.kz") is False


def test_get_returns_copy(registry, valid):
    registry.register(**valid)
    registry.get("aigerim@enu.kz")["name"] = "Hacked"
    assert registry.get("aigerim@enu.kz")["name"] == "Айгерім Серікова"


def test_by_group_sorted(registry, valid):
    registry.register(**valid)
    registry.register("Асхат Омаров", 23, "askhat@enu.kz", "+77011110008", "IS-21")
    registry.register("Дана Әбілқызы", 18, "dana@enu.kz", "+77011110003", "IS-22")
    names = [s["name"] for s in registry.by_group("IS-21")]
    assert names == sorted(names) and len(names) == 2


def test_search_case_insensitive(registry, valid):
    registry.register(**valid)
    assert len(registry.search("АЙГЕРІМ")) == 1
    assert len(registry.search("@enu.kz")) == 1
    assert registry.search("zzz") == []


def test_stats(registry, valid):
    assert registry.stats() == {"total": 0, "average_age": 0.0, "per_group": {}}
    registry.register(**valid)
    registry.register("Дана Әбілқызы", 21, "dana@enu.kz", "+77011110003", "IS-22")
    stats = registry.stats()
    assert stats["total"] == 2
    assert stats["average_age"] == 20.0
    assert stats["per_group"] == {"IS-21": 1, "IS-22": 1}
