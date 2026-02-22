# models.py
from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Group:
    id: int
    name: str
    specialty: str
    course: int
    enrollment_year: int
    curator: Optional[str]


@dataclass
class Student:
    id: int
    full_name: str
    birth_date: Optional[date]
    address: Optional[str]
    phone: Optional[str]
    email: Optional[str]
    group_id: Optional[int]