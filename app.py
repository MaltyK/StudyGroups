from flask import Flask, render_template, request, redirect, url_for, flash
import datetime
from db import Database

app = Flask(__name__)
app.config['SECRET_KEY'] = 'super-secret-key-12345'

print("Попытка создать объект Database...")
try:
    db = Database()
    print("Database объект создан успешно")
    print("Вызываем create_tables() явно...")
    db.create_tables()
    print("create_tables() выполнен без исключений")
except Exception as e:
    print("Критическая ошибка при инициализации базы:")
    print(e)
    print("Программа остановлена. Исправьте проблему и перезапустите.")
    import sys
    sys.exit(1)

db = Database() 

@app.route('/')
def index():
    return render_template('index.html')


# ====================== ГРУППЫ ======================
@app.route('/groups')
def groups():
    groups_list = db.get_all_groups()
    return render_template('groups.html', groups=groups_list)


@app.route('/groups/add', methods=['GET', 'POST'])
def add_group_route():
    if request.method == 'POST':
        try:
            name = request.form['name'].strip().upper()
            specialty = request.form['specialty'].strip()
            course = int(request.form['course'])
            year = int(request.form['enrollment_year'])
            curator = request.form.get('curator', '').strip() or None

            gid = db.add_group(name, specialty, course, year, curator)
            flash(f'Группа добавлена! ID = {gid}', 'success')
            return redirect(url_for('groups'))
        except Exception as e:
            flash(f'Ошибка: {e}', 'danger')

    return render_template('group_form.html', title="Добавить группу",
                           action=url_for('add_group_route'), group=None)


@app.route('/groups/edit/<int:group_id>', methods=['GET', 'POST'])
def edit_group_route(group_id):
    if request.method == 'POST':
        try:
            name = request.form['name'].strip().upper()
            specialty = request.form['specialty'].strip()
            course = int(request.form['course'])
            year = int(request.form['enrollment_year'])
            curator = request.form.get('curator', '').strip() or None

            if db.update_group(group_id, name, specialty, course, year, curator):
                flash('Группа успешно обновлена!', 'success')
            else:
                flash('Группа не найдена', 'danger')
            return redirect(url_for('groups'))
        except Exception as e:
            flash(f'Ошибка: {e}', 'danger')

    group = db.get_group_by_id(group_id)
    if not group:
        flash('Группа не найдена', 'danger')
        return redirect(url_for('groups'))

    return render_template('group_form.html', title="Редактировать группу",
                           action=url_for('edit_group_route', group_id=group_id), group=group)


@app.route('/groups/delete/<int:group_id>', methods=['POST'])
def delete_group_route(group_id):
    try:
        if db.delete_group(group_id):
            flash('Группа удалена', 'success')
        else:
            flash('Группа не найдена', 'danger')
    except Exception as e:
        flash(f'Ошибка: {e}', 'danger')
    return redirect(url_for('groups'))


# ====================== СТУДЕНТЫ ======================
@app.route('/students')
def students():
    search_term = request.args.get('search', '').strip()
    group_id_str = request.args.get('group_id', '').strip()
    group_id = None
    if group_id_str:
        try:
            group_id = int(group_id_str)
        except ValueError:
            pass

    if group_id is not None:
        students_list = db.get_students(group_id=group_id)
    elif search_term:
        students_list = db.get_students(search_term=search_term)
    else:
        students_list = db.get_students()

    groups = db.get_all_groups()
    return render_template('students.html',
                           students=students_list,
                           search_term=search_term,
                           group_id=group_id_str,
                           groups=groups)


@app.route('/students/add', methods=['GET', 'POST'])
def add_student_route():
    if request.method == 'POST':
        full_name = request.form['full_name'].strip()
        if not full_name:
            flash('ФИО обязательно!', 'danger')
            return render_template('student_form.html', groups=db.get_all_groups())

        birth_str = request.form.get('birth_date', '').strip()
        birth_date = None
        if birth_str:
            try:
                birth_date = datetime.datetime.strptime(birth_str, "%Y-%m-%d").date()
            except ValueError:
                flash('Неверный формат даты!', 'danger')
                return render_template('student_form.html', groups=db.get_all_groups())

        address = request.form.get('address', '').strip() or None
        phone = request.form.get('phone', '').strip() or None
        email = request.form.get('email', '').strip() or None

        group_id = None
        group_id_str = request.form.get('group_id', '').strip()
        if group_id_str:
            try:
                group_id = int(group_id_str)
            except ValueError:
                flash('ID группы должен быть числом', 'danger')

        try:
            sid = db.add_student(full_name, birth_date, address, phone, email, group_id)
            flash(f'Студент добавлен! ID = {sid}', 'success')
            return redirect(url_for('students'))
        except Exception as e:
            flash(f'Ошибка базы: {e}', 'danger')

    return render_template('student_form.html', groups=db.get_all_groups())


# ====================== ОТЧЁТЫ ======================
@app.route('/reports')
def reports():
    groups_list = db.get_all_groups()

    db.cursor.execute("""
        SELECT g.name, g.specialty, COUNT(s.id) AS cnt
        FROM groups g
        LEFT JOIN students s ON g.id = s.group_id
        GROUP BY g.id, g.name, g.specialty
        ORDER BY cnt DESC, g.name;
    """)
    count_rows = db.cursor.fetchall()

    return render_template('reports.html', groups=groups_list, counts=count_rows)


if __name__ == '__main__':
    print("🚀 Запуск веб-сервера...")
    app.run(debug=True)