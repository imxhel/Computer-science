"""Student data model."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Student:
    first_name: str
    surname: str
    class_number: int
    class_letter: str
    id: int | None = None
