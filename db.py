import psycopg2
from psycopg2 import Error
import psycopg2.errors
from config import DB_CONFIG
from datetime import date
from typing import Optional, List, Tuple

class Database:
    def __init__(self):
        self.conn = None
        self.cursor = None
        self.connect()

    def connect(self):
        try:
            dsn = (
                f"dbname={DB_CONFIG['dbname']} "
                f"user={DB_CONFIG['user']} "
                f"password={DB_CONFIG['password']} "
                f"host={DB_CONFIG['host']} "
                f"port={DB_CONFIG['port']} "
                f"client_encoding=UTF8"
            )
            self.conn = psycopg2.connect(dsn)
            self.conn.autocommit = False
            self.cursor = self.conn.cursor()
            print("Подключение к PostgreSQL успешно")
        except Exception as e:
            print(f"Ошибка подключения: {e}")
            raise

    def create_tables(self):
        try:
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS groups (
                    id              SERIAL          PRIMARY KEY,
                    name            VARCHAR(10)     UNIQUE NOT NULL,
                    specialty       VARCHAR(100)    NOT NULL,
                    course          INTEGER         CHECK (course BETWEEN 1 AND 4),
                    enrollment_year INTEGER         CHECK (enrollment_year >= 2000 AND enrollment_year <= 2100),
                    curator         VARCHAR(100)
                );

                CREATE TABLE IF NOT EXISTS students (
                    id          SERIAL          PRIMARY KEY,
                    full_name   VARCHAR(150)    NOT NULL,
                    birth_date  DATE,
                    address     VARCHAR(200),
                    phone       VARCHAR(20),
                    email       VARCHAR(100),
                    group_id    INTEGER         REFERENCES groups(id) ON DELETE SET NULL,
                    
                    CONSTRAINT valid_email_pattern
                        CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$')
                );

                CREATE INDEX IF NOT EXISTS idx_students_group_id ON students(group_id);
                CREATE INDEX IF NOT EXISTS idx_students_full_name ON students(LOWER(full_name));
            """)
            self.conn.commit()
            print("Таблицы созданы или уже существуют")
        except Exception as e:
            self.conn.rollback()
            print(f"Ошибка создания таблиц: {e}")
            raise

    # ─── Группы ───────────────────────────────────────────────

    def add_group(self, name: str, specialty: str, course: int, enrollment_year: int, curator: Optional[str] = None) -> int:
        try:
            self.cursor.execute("""
                INSERT INTO groups (name, specialty, course, enrollment_year, curator)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id;
            """, (name.strip().upper(), specialty.strip(), course, enrollment_year, curator.strip() if curator else None))
            gid = self.cursor.fetchone()[0]
            self.conn.commit()
            return gid
        except psycopg2.errors.UniqueViolation:
            self.conn.rollback()
            raise ValueError(f"Группа с кодом '{name}' уже существует")
        except Exception as e:
            self.conn.rollback()
            raise

    def get_all_groups(self) -> List[Tuple]:
        self.cursor.execute("""
            SELECT id, name, specialty, course, enrollment_year, curator
            FROM groups ORDER BY name
        """)
        return self.cursor.fetchall()

    def get_group_by_id(self, gid: int) -> Optional[Tuple]:
        self.cursor.execute("""
            SELECT id, name, specialty, course, enrollment_year, curator
            FROM groups WHERE id = %s
        """, (gid,))
        return self.cursor.fetchone()

    def update_group(self, gid: int, name: str, specialty: str, course: int, enrollment_year: int, curator: Optional[str] = None) -> bool:
        try:
            self.cursor.execute("""
                UPDATE groups 
                SET name = %s, specialty = %s, course = %s, enrollment_year = %s, curator = %s
                WHERE id = %s
                RETURNING id
            """, (name.strip().upper(), specialty.strip(), course, enrollment_year, curator.strip() if curator else None, gid))
            updated = self.cursor.fetchone() is not None
            if updated:
                self.conn.commit()
            else:
                self.conn.rollback()
            return updated
        except psycopg2.errors.UniqueViolation:
            self.conn.rollback()
            raise ValueError(f"Группа с кодом '{name}' уже существует")
        except Exception as e:
            self.conn.rollback()
            raise

    def delete_group(self, gid: int) -> bool:
        self.cursor.execute("DELETE FROM groups WHERE id = %s RETURNING id", (gid,))
        deleted = self.cursor.fetchone() is not None
        if deleted:
            self.conn.commit()
        return deleted

    # ─── Студенты ─────────────────────────────────────────────

    def add_student(self, full_name: str, birth_date: Optional[date], address: Optional[str],
                    phone: Optional[str], email: Optional[str], group_id: Optional[int]) -> int:
        try:
            self.cursor.execute("""
                INSERT INTO students (full_name, birth_date, address, phone, email, group_id)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id;
            """, (full_name.strip(), birth_date, address, phone, email, group_id))
            sid = self.cursor.fetchone()[0]
            self.conn.commit()
            return sid
        except Exception as e:
            self.conn.rollback()
            raise

    def get_students_in_group(self, group_id: int) -> List[Tuple]:
        self.cursor.execute("""
            SELECT id, full_name, birth_date, address, phone, email
            FROM students WHERE group_id = %s ORDER BY full_name
        """, (group_id,))
        return self.cursor.fetchall()

    def search_student_by_name(self, term: str) -> List[Tuple]:
        term = f"%{term.strip().lower()}%"
        self.cursor.execute("""
            SELECT id, full_name, group_id
            FROM students WHERE LOWER(full_name) LIKE %s ORDER BY full_name
        """, (term,))
        return self.cursor.fetchall()

    def get_students(self, group_id: Optional[int] = None, search_term: Optional[str] = None) -> List[Tuple]:
        """Универсальный метод для веб-интерфейса"""
        if search_term:
            term = f"%{search_term.strip().lower()}%"
            self.cursor.execute("""
                SELECT s.id, s.full_name, s.birth_date, s.address, s.phone, s.email,
                       s.group_id, COALESCE(g.name, '—') AS group_name
                FROM students s LEFT JOIN groups g ON s.group_id = g.id
                WHERE LOWER(s.full_name) LIKE %s
                ORDER BY s.full_name
            """, (term,))
        elif group_id is not None:
            self.cursor.execute("""
                SELECT s.id, s.full_name, s.birth_date, s.address, s.phone, s.email,
                       s.group_id, COALESCE(g.name, '—') AS group_name
                FROM students s LEFT JOIN groups g ON s.group_id = g.id
                WHERE s.group_id = %s
                ORDER BY s.full_name
            """, (group_id,))
        else:
            self.cursor.execute("""
                SELECT s.id, s.full_name, s.birth_date, s.address, s.phone, s.email,
                       s.group_id, COALESCE(g.name, '—') AS group_name
                FROM students s LEFT JOIN groups g ON s.group_id = g.id
                ORDER BY s.full_name
            """)
        return self.cursor.fetchall()

    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()