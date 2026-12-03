from student_registration import StudentRegistry


def fill(registry, valid):
    registry.register(**valid)
    registry.register("Дана Әбілқызы", 18, "dana@enu.kz", "+77011110003", "IS-22")


def test_to_csv_header_and_rows(registry, valid):
    fill(registry, valid)
    lines = registry.to_csv().splitlines()
    assert lines[0] == "name,age,email,phone,group"
    assert len(lines) == 3


def test_save_and_load_roundtrip(registry, valid, tmp_path):
    fill(registry, valid)
    path = tmp_path / "students.csv"
    assert registry.save_csv(path) == 2
    other = StudentRegistry()
    added, errors = other.load_csv(path)
    assert (added, errors) == (2, [])
    assert other.get("dana@enu.kz")["group"] == "IS-22"


def test_load_reports_bad_rows(registry, tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text(
        "name,age,email,phone,group\n"
        "Айгерім Серікова,19,aigerim@enu.kz,+77011110001,IS-21\n"
        "Қате Жас,abc,x@enu.kz,+77011110002,IS-21\n"
        "Қате Топ,20,y@enu.kz,+77011110003,IS-99\n",
        encoding="utf-8")
    added, errors = registry.load_csv(path)
    assert added == 1
    assert len(errors) == 2 and errors[0].startswith("жол 3")


def test_load_missing_column(registry, tmp_path):
    path = tmp_path / "short.csv"
    path.write_text("name,age\nАйгерім Серікова,19\n", encoding="utf-8")
    added, errors = registry.load_csv(path)
    assert added == 0 and len(errors) == 1
