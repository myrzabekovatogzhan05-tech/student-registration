"""Студенттерді тіркеу, іздеу, жою және статистика."""
from .validators import (validate_age, validate_email, validate_group,
                         validate_name, validate_phone)


class RegistrationError(ValueError):
    """Тіркеу деректері дұрыс емес немесе студент қайталанады."""


class StudentRegistry:
    """Студенттер тізімін жадта сақтайтын қарапайым репозиторий."""

    def __init__(self):
        self._students = {}

    def __len__(self):
        return len(self._students)

    def register(self, name, age, email, phone, group):
        """Жаңа студентті тіркейді; қате болса RegistrationError көтереді."""
        if not validate_name(name):
            raise RegistrationError("Аты-жөні дұрыс емес")
        if not validate_age(age):
            raise RegistrationError("Жас 16 мен 100 аралығында болуы керек")
        if not validate_email(email):
            raise RegistrationError("E-mail форматы дұрыс емес")
        if not validate_phone(phone):
            raise RegistrationError("Телефон +7XXXXXXXXXX форматында болуы керек")
        if not validate_group(group):
            raise RegistrationError("Топ табылмады")
        key = email.strip().lower()
        if key in self._students:
            raise RegistrationError("Бұл e-mail бұрын тіркелген")
        student = {"name": name.strip(), "age": age, "email": key,
                   "phone": phone.strip(), "group": group}
        self._students[key] = student
        return dict(student)

    def get(self, email):
        """E-mail бойынша студентті қайтарады немесе None."""
        student = self._students.get(email.strip().lower())
        return dict(student) if student else None

    def delete(self, email):
        """Студентті жояды; табылса True."""
        return self._students.pop(email.strip().lower(), None) is not None

    def by_group(self, group):
        """Топтағы студенттер, аты бойынша сұрыпталған."""
        found = [dict(s) for s in self._students.values() if s["group"] == group]
        return sorted(found, key=lambda s: s["name"])

    def search(self, text):
        """Аты немесе e-mail бойынша іздеу (регистрге тәуелсіз)."""
        needle = text.strip().casefold()
        return [dict(s) for s in self._students.values()
                if needle in s["name"].casefold() or needle in s["email"]]

    def stats(self):
        """Жалпы саны, орташа жас және топтар бойынша саны."""
        total = len(self._students)
        per_group = {}
        for student in self._students.values():
            per_group[student["group"]] = per_group.get(student["group"], 0) + 1
        average = round(sum(s["age"] for s in self._students.values()) / total, 1) if total else 0.0
        return {"total": total, "average_age": average, "per_group": per_group}
