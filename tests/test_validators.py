import pytest

from student_registration import (validate_age, validate_email, validate_group,
                                  validate_name, validate_phone)


@pytest.mark.parametrize("name", ["Айгерім Серікова", "Anna-Maria", "O'Neil", "Ли"])
def test_name_valid(name):
    assert validate_name(name)


@pytest.mark.parametrize("name", ["", "А", "Aigerim123", "<script>", "  ", None, 42, "A" * 61])
def test_name_invalid(name):
    assert not validate_name(name)


@pytest.mark.parametrize("age", [16, 17, 25, 99, 100])
def test_age_valid_including_boundaries(age):
    assert validate_age(age)


@pytest.mark.parametrize("age", [15, 0, -1, 101, "20", 20.5, None, True])
def test_age_invalid(age):
    assert not validate_age(age)


@pytest.mark.parametrize("email", ["a@enu.kz", " user.name@mail.ru ", "x@y.com"])
def test_email_valid(email):
    assert validate_email(email)


@pytest.mark.parametrize("email", ["", "no-at.kz", "a@b", "a b@enu.kz", None])
def test_email_invalid(email):
    assert not validate_email(email)


@pytest.mark.parametrize("phone", ["+77011110001", "+77771234567"])
def test_phone_valid(phone):
    assert validate_phone(phone)


@pytest.mark.parametrize("phone", ["87011110001", "+7701111000", "+770111100012", "+7abc1110001", None])
def test_phone_invalid(phone):
    assert not validate_phone(phone)


@pytest.mark.parametrize("group", ["IS-21", "IS-24"])
def test_group_valid(group):
    assert validate_group(group)


@pytest.mark.parametrize("group", ["IS-99", "", None])
def test_group_invalid(group):
    assert not validate_group(group)
