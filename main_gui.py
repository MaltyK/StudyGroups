import tkinter as tk
from tkinter import ttk, messagebox
import datetime
from db import Database


class GroupDialog:
    def __init__(self, parent, db, is_edit=False, group_data=None):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Редактировать группу" if is_edit else "Добавить группу")
        self.dialog.grab_set()
        self.db = db
        self.is_edit = is_edit
        self.group_id = group_data[0] if is_edit and group_data else None

        self.create_form(group_data)

    def create_form(self, group_data):
        row = 0
        labels = ["Код группы (например ИС-26):", "Специальность:",
                  "Курс (1-4):", "Год набора (2000-2100):", "ФИО куратора (можно пусто):"]

        defaults = group_data[1:] if group_data else ["", "", "1", "2024", ""]
        self.entries = {}

        for i, text in enumerate(labels):
            ttk.Label(self.dialog, text=text).grid(row=row, column=0, sticky="e", padx=10, pady=6)

            if i == 2:  # курс
                self.entries["course"] = tk.Spinbox(self.dialog, from_=1, to=4, width=8)
                self.entries["course"].grid(row=row, column=1, padx=10, pady=6, sticky="w")
                if defaults:
                    self.entries["course"].delete(0, tk.END)
                    self.entries["course"].insert(0, defaults[2])
            elif i == 3:  # год
                self.entries["year"] = tk.Spinbox(self.dialog, from_=2000, to=2100, width=8)
                self.entries["year"].grid(row=row, column=1, padx=10, pady=6, sticky="w")
                if defaults:
                    self.entries["year"].delete(0, tk.END)
                    self.entries["year"].insert(0, defaults[3])
            else:
                entry = ttk.Entry(self.dialog, width=35)
                entry.grid(row=row, column=1, padx=10, pady=6, sticky="w")
                if defaults:
                    entry.insert(0, defaults[i])
                self.entries[f"e{i}"] = entry
            row += 1

        btn_frame = ttk.Frame(self.dialog)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=15)
        ttk.Button(btn_frame, text="Сохранить", command=self.save).pack(side=tk.LEFT, padx=8)
        ttk.Button(btn_frame, text="Отмена", command=self.dialog.destroy).pack(side=tk.LEFT, padx=8)

    def save(self):
        try:
            name = self.entries["e0"].get().strip().upper()
            specialty = self.entries["e1"].get().strip()
            course = int(self.entries["course"].get())
            year = int(self.entries["year"].get())
            curator = self.entries["e4"].get().strip() or None

            if self.is_edit:
                if self.db.update_group(self.group_id, name, specialty, course, year, curator):
                    messagebox.showinfo("Успех", "Группа успешно обновлена")
                else:
                    messagebox.showerror("Ошибка", "Не удалось обновить группу")
            else:
                gid = self.db.add_group(name, specialty, course, year, curator)
                messagebox.showinfo("Успех", f"Группа добавлена!\nID = {gid}")

            self.dialog.destroy()
        except ValueError as ve:
            messagebox.showerror("Ошибка", str(ve))
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))


class StudentDialog:
    def __init__(self, parent, db):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Добавить студента")
        self.dialog.grab_set()
        self.db = db
        self.create_form()

    def create_form(self):
        row = 0
        ttk.Label(self.dialog, text="ФИО студента:").grid(row=row, column=0, sticky="e", padx=10, pady=6)
        self.full_name = ttk.Entry(self.dialog, width=45)
        self.full_name.grid(row=row, column=1, padx=10, pady=6)
        row += 1

        ttk.Label(self.dialog, text="Дата рождения (ГГГГ-ММ-ДД):").grid(row=row, column=0, sticky="e", padx=10, pady=6)
        self.birth = ttk.Entry(self.dialog, width=20)
        self.birth.grid(row=row, column=1, padx=10, pady=6, sticky="w")
        row += 1

        ttk.Label(self.dialog, text="Адрес:").grid(row=row, column=0, sticky="e", padx=10, pady=6)
        self.address = ttk.Entry(self.dialog, width=45)
        self.address.grid(row=row, column=1, padx=10, pady=6)
        row += 1

        ttk.Label(self.dialog, text="Телефон:").grid(row=row, column=0, sticky="e", padx=10, pady=6)
        self.phone = ttk.Entry(self.dialog, width=25)
        self.phone.grid(row=row, column=1, padx=10, pady=6, sticky="w")
        row += 1

        ttk.Label(self.dialog, text="Email:").grid(row=row, column=0, sticky="e", padx=10, pady=6)
        self.email = ttk.Entry(self.dialog, width=35)
        self.email.grid(row=row, column=1, padx=10, pady=6, sticky="w")
        row += 1

        ttk.Label(self.dialog, text="ID группы:").grid(row=row, column=0, sticky="e", padx=10, pady=6)
        self.group_id = ttk.Entry(self.dialog, width=10)
        self.group_id.grid(row=row, column=1, padx=10, pady=6, sticky="w")
        row += 1

        btn_frame = ttk.Frame(self.dialog)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=15)
        ttk.Button(btn_frame, text="Добавить", command=self.save).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Отмена", command=self.dialog.destroy).pack(side=tk.LEFT, padx=10)

    def save(self):
        full_name = self.full_name.get().strip()
        if not full_name:
            messagebox.showerror("Ошибка", "ФИО обязательно!")
            return

        birth_str = self.birth.get().strip()
        birth_date = None
        if birth_str:
            try:
                birth_date = datetime.datetime.strptime(birth_str, "%Y-%m-%d").date()
            except ValueError:
                messagebox.showerror("Ошибка", "Неверный формат даты!\nИспользуйте ГГГГ-ММ-ДД")
                return

        try:
            group_id = int(self.group_id.get()) if self.group_id.get().strip() else None
        except ValueError:
            messagebox.showerror("Ошибка", "ID группы должен быть числом")
            return

        try:
            sid = self.db.add_student(
                full_name,
                birth_date,
                self.address.get().strip() or None,
                self.phone.get().strip() or None,
                self.email.get().strip() or None,
                group_id
            )
            messagebox.showinfo("Успех", f"Студент добавлен!\nID = {sid}")
            self.dialog.destroy()
        except Exception as e:
            messagebox.showerror("Ошибка базы", str(e))


class EducationGUI:
    def __init__(self):                                 
        self.root = tk.Tk()
        self.root.title("Информационная система управления учебными группами")
        self.root.geometry("1250x720")
        self.root.minsize(1000, 600)

        self.db = Database()
        self.db.create_tables()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.create_notebook()
        self.root.mainloop()

    def on_close(self):
        if hasattr(self, "db") and self.db:
            self.db.close()
        self.root.destroy()

    def create_notebook(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Вкладка 1 — Группы
        groups_tab = ttk.Frame(self.notebook)
        self.notebook.add(groups_tab, text="Группы")
        self.setup_groups_tab(groups_tab)

        # Вкладка 2 — Студенты
        students_tab = ttk.Frame(self.notebook)
        self.notebook.add(students_tab, text="Студенты")
        self.setup_students_tab(students_tab)

        # Вкладка 3 — Отчёты
        reports_tab = ttk.Frame(self.notebook)
        self.notebook.add(reports_tab, text="Отчёты")
        self.setup_reports_tab(reports_tab)

    # ====================== ГРУППЫ ======================
    def setup_groups_tab(self, parent):
        cols = ("ID", "Код", "Специальность", "Курс", "Год", "Куратор")
        self.groups_tree = ttk.Treeview(parent, columns=cols, show="headings", height=25)
        for i, col in enumerate(cols):
            self.groups_tree.heading(col, text=col)
            w = [60, 110, 320, 60, 80, 260][i]
            self.groups_tree.column(col, width=w, anchor="center" if i in (0, 3, 4) else "w")

        vsb = ttk.Scrollbar(parent, orient="vertical", command=self.groups_tree.yview)
        self.groups_tree.configure(yscrollcommand=vsb.set)
        self.groups_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        btn_frame = ttk.Frame(parent)
        btn_frame.pack(fill=tk.X, pady=8)
        ttk.Button(btn_frame, text="Обновить", command=self.load_groups).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Добавить группу", command=self.add_group).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Редактировать", command=self.edit_group).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Удалить", command=self.delete_group).pack(side=tk.LEFT, padx=5)

        self.load_groups()

    def load_groups(self):
        for item in self.groups_tree.get_children():
            self.groups_tree.delete(item)
        for g in self.db.get_all_groups():
            self.groups_tree.insert("", tk.END, values=g)

    def add_group(self):
        GroupDialog(self.root, self.db, is_edit=False)
        self.load_groups()

    def edit_group(self):
        sel = self.groups_tree.selection()
        if not sel:
            messagebox.showwarning("Выбор", "Выберите группу")
            return
        data = self.groups_tree.item(sel[0])["values"]
        GroupDialog(self.root, self.db, is_edit=True, group_data=data)
        self.load_groups()

    def delete_group(self):
        sel = self.groups_tree.selection()
        if not sel or not messagebox.askyesno("Удаление", "Удалить выбранную группу?\n(студенты останутся)"):
            return
        gid = self.groups_tree.item(sel[0])["values"][0]
        if self.db.delete_group(gid):
            messagebox.showinfo("Успех", "Группа удалена")
            self.load_groups()
        else:
            messagebox.showerror("Ошибка", "Группа не найдена")

    # ====================== СТУДЕНТЫ ======================
    def setup_students_tab(self, parent):
        top = ttk.Frame(parent)
        top.pack(fill=tk.X, pady=8)

        ttk.Label(top, text="ID группы:").pack(side=tk.LEFT, padx=5)
        self.group_id_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.group_id_var, width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(top, text="Показать студентов группы",
                   command=self.load_students_by_group).pack(side=tk.LEFT, padx=5)

        ttk.Label(top, text="Поиск по ФИО:").pack(side=tk.LEFT, padx=5)
        self.search_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.search_var, width=25).pack(side=tk.LEFT, padx=5)
        ttk.Button(top, text="Найти", command=self.search_students).pack(side=tk.LEFT, padx=5)

        ttk.Button(top, text="Добавить студента", command=self.add_student).pack(side=tk.RIGHT, padx=10)

        cols = ("ID", "ФИО", "Дата рождения", "Адрес", "Телефон", "Email", "Группа")
        self.students_tree = ttk.Treeview(parent, columns=cols, show="headings", height=25)
        widths = [60, 320, 110, 200, 130, 220, 80]
        for col, w in zip(cols, widths):
            self.students_tree.heading(col, text=col)
            self.students_tree.column(col, width=w)

        vsb = ttk.Scrollbar(parent, orient="vertical", command=self.students_tree.yview)
        self.students_tree.configure(yscrollcommand=vsb.set)
        self.students_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

    def load_students_by_group(self):
        try:
            gid = int(self.group_id_var.get().strip())
        except ValueError:
            messagebox.showerror("Ошибка ввода", "ID группы должен быть целым числом")
            return
        except Exception as e:
            messagebox.showerror("Неизвестная ошибка", f"При чтении ID: {e}")
            return

        for item in self.students_tree.get_children():
            self.students_tree.delete(item)

        try:
            students = self.db.get_students_in_group(gid)
        except Exception as e:
            messagebox.showerror("Ошибка базы данных", f"Не удалось загрузить студентов:\n{e}")
            return

        if not students:
            self.students_tree.insert("", tk.END, values=("", "В этой группе нет студентов", "", "", "", "", gid))
            return

        for s in students:
            birth = s[2].strftime("%d.%m.%Y") if s[2] else "—"
            values = (
                s[0],
                s[1],
                birth,
                s[3] or "—",
                s[4] or "—",
                s[5] or "—",
                gid
            )
            self.students_tree.insert("", tk.END, values=values)

    def search_students(self):
        term = self.search_var.get().strip()
        if not term:
            messagebox.showinfo("Поиск", "Введите часть ФИО")
            return

        for item in self.students_tree.get_children():
            self.students_tree.delete(item)

        results = self.db.search_student_by_name(term)
        for r in results:
            values = (r[0], r[1], "—", "—", "—", "—", r[2] or "—")
            self.students_tree.insert("", tk.END, values=values)

    def add_student(self):
        StudentDialog(self.root, self.db)

    # ====================== ОТЧЁТЫ ======================
    def setup_reports_tab(self, parent):
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(pady=15)
        ttk.Button(btn_frame, text="Список всех групп",
                   command=self.show_groups_report).pack(side=tk.LEFT, padx=15)
        ttk.Button(btn_frame, text="Группы и количество студентов",
                   command=self.show_count_report).pack(side=tk.LEFT, padx=15)

        self.report_text = tk.Text(parent, font=("Consolas", 10), wrap=tk.NONE)
        vsb = ttk.Scrollbar(parent, orient="vertical", command=self.report_text.yview)
        self.report_text.configure(yscrollcommand=vsb.set)

        self.report_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

    def show_groups_report(self):
        self.report_text.delete(1.0, tk.END)
        groups = self.db.get_all_groups()
        if not groups:
            self.report_text.insert(tk.END, "Групп пока нет.\n")
            return

        header = f"{'ID':>4} {'Код':<10} {'Специальность':<35} {'Курс':^5} {'Год':^6} {'Куратор':<30}\n"
        self.report_text.insert(tk.END, header + "-" * 120 + "\n")
        for g in groups:
            line = f"{g[0]:>4} {g[1]:<10} {g[2]:<35} {g[3]:^5} {g[4]:^6} {g[5] or '—':<30}\n"
            self.report_text.insert(tk.END, line)

    def show_count_report(self):
        self.report_text.delete(1.0, tk.END)
        try:
            self.db.cursor.execute("""
                SELECT g.name, g.specialty, COUNT(s.id) AS cnt
                FROM groups g
                LEFT JOIN students s ON g.id = s.group_id
                GROUP BY g.id, g.name, g.specialty
                ORDER BY cnt DESC, g.name;
            """)
            rows = self.db.cursor.fetchall()
            if not rows:
                self.report_text.insert(tk.END, "Нет данных.\n")
                return

            header = f"{'Группа':<12} {'Специальность':<40} {'Студентов':>10}\n"
            self.report_text.insert(tk.END, header + "-" * 75 + "\n")
            for r in rows:
                self.report_text.insert(tk.END, f"{r[0]:<12} {r[1]:<40} {r[2]:>10}\n")
        except Exception as e:
            self.report_text.insert(tk.END, f"Ошибка: {e}\n")

if __name__ == "__main__":
    EducationGUI()