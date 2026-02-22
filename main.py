from db import Database
from ui import print_menu, input_group_data, input_student_data, print_header
from reports import print_groups_report, print_group_students, print_count_report
from colorama import Fore, Style, init

init(autoreset=True)

def main():
    db = Database()
    db.create_tables()

    while True:
        choice = print_menu()

        try:
            if choice == "1":
                print_header("Добавление группы")
                data = input_group_data()
                gid = db.add_group(*data)
                print(f"{Fore.GREEN}Группа добавлена! ID = {gid}{Style.RESET_ALL}")

            elif choice == "2":
                print_header("Список групп")
                print_groups_report(db)

            elif choice == "3":
                print_header("Редактирование группы")
                try:
                    gid = int(input("ID группы для изменения: "))
                    print("Функция редактирования частично реализована (расширьте при необходимости)")
                except ValueError:
                    print(f"{Fore.RED}Неверный ID{Style.RESET_ALL}")

            elif choice == "4":
                print_header("Удаление группы")
                try:
                    gid = int(input("ID группы: "))
                    if db.delete_group(gid):
                        print(f"{Fore.GREEN}Группа удалена{Style.RESET_ALL}")
                    else:
                        print("Группа не найдена")
                except ValueError as ve:
                    print(f"{Fore.RED}{ve}{Style.RESET_ALL}")
                except Exception as e:
                    print(f"{Fore.RED}{e}{Style.RESET_ALL}")

            elif choice == "5":
                print_header("Добавление студента")
                data = input_student_data()
                try:
                    sid = db.add_student(*data)
                    print(f"{Fore.GREEN}Студент добавлен! ID = {sid}{Style.RESET_ALL}")
                except Exception as e:
                    print(f"{Fore.RED}Ошибка: {e}{Style.RESET_ALL}")

            elif choice == "6":
                print_header("Студенты группы")
                try:
                    gid = int(input("ID группы: "))
                    print_group_students(db, gid)
                except ValueError:
                    print(f"{Fore.RED}Неверный ID{Style.RESET_ALL}")

            elif choice == "7":
                print_header("Поиск студента")
                term = input("Часть ФИО: ").strip()
                results = db.search_student_by_name(term)
                if not results:
                    print("Никто не найден.")
                else:
                    print(f"Найдено {len(results)} записей:")
                    for r in results:
                        print(f"• {r[1]} (группа {r[2] or '—'})")

            elif choice == "8":
                print_header("Отчёт: группы и количество студентов")
                print_count_report(db)

            elif choice == "0":
                print("До свидания!")
                break

            else:
                print(f"{Fore.RED}Неверный выбор{Style.RESET_ALL}")

        except Exception as e:
            print(f"{Fore.RED}Неожиданная ошибка: {e}{Style.RESET_ALL}")

    db.close()


if __name__ == "__main__":
    main()