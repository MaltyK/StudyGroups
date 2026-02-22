# tests/test_db.py
import pytest
from db import Database
from models import Group

@pytest.fixture
def db():
    db = Database(":memory:")  # В памяти для тестов
    db.create_tables()
    yield db
    db.close()

def test_add_group(db):
    g = Group(name="Тест-99", specialty="Тестовая", course=1, enrollment_year=2026, curator="Тестов Т.Т.")
    gid = db.add_group(g)
    assert gid > 0
    g2 = db.get_group_by_id(gid)
    assert g2.name == "Тест-99"

# Другие тесты: уникальность, удаление с проверкой, etc.