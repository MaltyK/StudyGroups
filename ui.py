# ui.py
import datetime
from colorama import Fore, Style, init

init(autoreset=True)


def print_header(text):
    print(f"\n{Fore.CYAN}{Style.BRIGHT}=== {text} ==={Style.RESET_ALL}")


def print_menu():
    print_header("ИНФОРМАЦИОННАЯ СИСТЕМА УПРАВЛЕНИЯ УЧЕБНЫМИ ГРУППАМИ")
    print("1.  Добавить группу")
    print("2.  Просмотреть все группы")
    print("3.  Редактировать группу")
    print("4.  Удалить группу")
    print("5.  Добавить студента")
    print("6.  Просмотреть студентов группы")
    print("7.  Поиск студента по ФИО")
    print("8.  Отчёт: группы и количество студентов")
    print("0.  Выход")
    return input(f"{Fore.YELLOW}Выберите действие → {Style.RESET_ALL}")


def input_group_data():
    name = input("Код группы (например ИС-26): ").strip().upper()
    specialty = input("Специальность: ").strip()
    while True:
        try:
            course = int(input("Курс (1-4): "))
            if 1 <= course <= 4:
                break
            print(f"{Fore.RED}Курс должен быть от 1 до 4{Style.RESET_ALL}")
        except ValueError:
            print(f"{Fore.RED}Введите число{Style.RESET_ALL}")
    while True:
        try:
            year = int(input("Год набора (например 2024): "))
            if 2000 <= year <= 2100:
                break
            print(f"{Fore.RED}Год от 2000 до 2100{Style.RESET_ALL}")
        except ValueError:
            print(f"{Fore.RED}Введите число{Style.RESET_ALL}")
    curator = input("ФИО куратора (можно пусто): ").strip() or None
    return name, specialty, course, year, curator


def input_student_data():
    full_name = input("ФИО студента: ").strip()
    birth = input("Дата рождения (ГГГГ-ММ-ДД, можно пусто): ").strip()
    birth_date = None
    if birth:
        try:
            birth_date = datetime.datetime.strptime(birth, "%Y-%m-%d").date()
        except ValueError:
            print(f"{Fore.RED}Неверный формат даты! Пропущена.{Style.RESET_ALL}")
    address = input("Адрес (можно пусто): ").strip() or None
    phone = input("Телефон (можно пусто): ").strip() or None
    email = input("Email (можно пусто): ").strip() or None
    while True:
        try:
            group_id = int(input("ID группы: "))
            break
        except ValueError:
            print(f"{Fore.RED}Введите число{Style.RESET_ALL}")
    return full_name, birth_date, address, phone, email, group_id