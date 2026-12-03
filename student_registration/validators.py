"""Тіркеу формасының өрістерін тексеру функциялары."""
import re

GROUPS = ("IS-21", "IS-22", "IS-23", "IS-24")
MIN_AGE = 16
MAX_AGE = 100

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
_NAME_RE = re.compile(r"^[^\W\d_]+(?:[ '\-][^\W\d_]+)*$")
_PHONE_RE = re.compile(r"^\+7\d{10}$")


def validate_name(name):
    """Аты-жөні: тек әріптер, бос орын, дефис, апостроф; 2..60 таңба."""
    if not isinstance(name, str):
        return False
    name = name.strip()
    return 2 <= len(name) <= 60 and bool(_NAME_RE.match(name))


def validate_age(age):
    """Жас: бүтін сан, MIN_AGE..MAX_AGE аралығы (шекаралар кіреді)."""
    if isinstance(age, bool) or not isinstance(age, int):
        return False
    return MIN_AGE <= age <= MAX_AGE


def validate_email(email):
    """E-mail форматы."""
    return isinstance(email, str) and bool(_EMAIL_RE.match(email.strip()))


def validate_phone(phone):
    """Телефон: +7 және 10 цифр."""
    return isinstance(phone, str) and bool(_PHONE_RE.match(phone.strip()))


def validate_group(group):
    """Топ тізімде болуы керек."""
    return group in GROUPS
