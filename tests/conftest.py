import pytest

from student_registration import StudentRegistry


@pytest.fixture
def registry():
    return StudentRegistry()


@pytest.fixture
def valid():
    return {"name": "Айгерім Серікова", "age": 19, "email": "aigerim@enu.kz",
            "phone": "+77011110001", "group": "IS-21"}
