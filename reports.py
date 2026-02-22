# reports.py
def print_groups_report(db):
    groups = db.get_all_groups()
    if not groups:
        print("Групп пока нет.")
        return

    print(f"{'ID':>4} {'Код':<10} {'Специальность':<35} {'Курс'} {'Год'} {'Куратор':<30}")
    print("-" * 110)
    for g in groups:
        print(f"{g[0]:>4} {g[1]:<10} {g[2]:<35} {g[3]:^4} {g[4]:^4} {g[5] or '—':<30}")


def print_group_students(db, group_id):
    group = db.get_group_by_id(group_id)
    if not group:
        print("Группа не найдена.")
        return

    print(f"\nГруппа: {group[1]} — {group[2]} (курс {group[3]}, набор {group[4]})")
    print(f"Куратор: {group[5] or '—'}")
    students = db.get_students_in_group(group_id)
    if not students:
        print("В группе пока нет студентов.")
        return

    print(f"{'№':>3} {'ФИО':<40} {'Дата рожд.':<12} {'Телефон':<15} {'Email':<30}")
    print("-" * 110)
    for i, s in enumerate(students, 1):
        birth = s[2].strftime("%d.%m.%Y") if s[2] else "—"
        print(f"{i:>3} {s[1]:<40} {birth:<12} {s[4] or '—':<15} {s[5] or '—':<30}")


def print_count_report(db):
    db.cursor.execute("""
        SELECT g.name, g.specialty, COUNT(s.id) AS cnt
        FROM groups g
        LEFT JOIN students s ON g.id = s.group_id
        GROUP BY g.id, g.name, g.specialty
        ORDER BY cnt DESC, g.name;
    """)
    rows = db.cursor.fetchall()
    if not rows:
        print("Нет данных.")
        return

    print(f"{'Группа':<10} {'Специальность':<40} {'Студентов':>9}")
    print("-" * 65)
    for r in rows:
        print(f"{r[0]:<10} {r[1]:<40} {r[2]:>9}")