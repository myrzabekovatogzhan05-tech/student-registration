"""Студенттерді тіркеу жүйесінің ядросы (ПР №14: CI/CD объектісі)."""
from .registry import RegistrationError, StudentRegistry
from .validators import validate_age, validate_email, validate_group, validate_name, validate_phone

__version__ = "1.0.0"
__all__ = [
    "RegistrationError", "StudentRegistry", "validate_age", "validate_email",
    "validate_group", "validate_name", "validate_phone",
]
