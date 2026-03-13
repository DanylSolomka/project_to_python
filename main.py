import json
import os
from datetime import datetime

DATA_FILE = "data.json"


# -------------------- Робота з файлом --------------------

def load_data():
    if not os.path.exists(DATA_FILE):
        return {"budget": 0, "expenses": []}

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


# -------------------- Допоміжні функції --------------------

def print_help():
    print("\nДоступні команди:")
    print("допомога")
    print("встановити бюджет")
    print("додати витрату")
    print("показати витрати")
    print("витрати за дату")
    print("витрати за період")
    print("витрати за категорією")
    print("залишок")
    print("звіт за категоріями")
    print("вийти\n")


def calculate_total_expenses(data):
    return sum(expense["amount"] for expense in data["expenses"])


def calculate_balance(data):
    return data["budget"] - calculate_total_expenses(data)


def validate_date(date_text):
    try:
        datetime.strptime(date_text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


# -------------------- Команди --------------------

def set_budget(data):
    try:
        amount = float(input("Введіть суму бюджету: "))
        if amount < 0:
            print("Бюджет не може бути від’ємним!")
            return
        data["budget"] = amount
        save_data(data)
        print("Бюджет встановлено.")
    except ValueError:
        print("Некоректна сума!")


def add_expense(data):
    try:
        amount = float(input("Сума: "))
        if amount <= 0:
            print("Сума повинна бути більшою за 0!")
            return
    except ValueError:
        print("Некоректна сума!")
        return

    category = input("Категорія: ")

    date = input("Дата (YYYY-MM-DD): ")
    if not validate_date(date):
        print("Некоректний формат дати!")
        return

    comment = input("Коментар (необов’язково): ")

    expense = {
        "amount": amount,
        "category": category,
        "date": date,
        "comment": comment
    }

    data["expenses"].append(expense)
    save_data(data)

    print("Витрату додано.")

    # Перевірка бюджету
    if calculate_total_expenses(data) > data["budget"]:
        print("⚠ УВАГА! Ви перевищили бюджет!")


def show_expenses(data, expenses=None):
    if expenses is None:
        expenses = data["expenses"]

    if not expenses:
        print("Список витрат порожній.")
        return

    print("\nСписок витрат:")
    for i, expense in enumerate(expenses, 1):
        print(f"{i}. {expense['date']} | {expense['category']} | "
              f"{expense['amount']} грн | {expense['comment']}")
    print()


def expenses_by_date(data):
    date = input("Введіть дату (YYYY-MM-DD): ")
    if not validate_date(date):
        print("Некоректний формат дати!")
        return

    filtered = [e for e in data["expenses"] if e["date"] == date]
    show_expenses(data, filtered)


def expenses_by_period(data):
    start_date = input("Початкова дата (YYYY-MM-DD): ")
    end_date = input("Кінцева дата (YYYY-MM-DD): ")

    if not validate_date(start_date) or not validate_date(end_date):
        print("Некоректний формат дати!")
        return

    filtered = [
        e for e in data["expenses"]
        if start_date <= e["date"] <= end_date
    ]

    show_expenses(data, filtered)


def expenses_by_category(data):
    category = input("Введіть категорію: ")
    filtered = [
        e for e in data["expenses"]
        if e["category"].lower() == category.lower()
    ]

    show_expenses(data, filtered)


def show_balance(data):
    balance = calculate_balance(data)
    print(f"Залишок бюджету: {balance:.2f} грн")


def category_report(data):
    report = {}

    for expense in data["expenses"]:
        category = expense["category"]
        report[category] = report.get(category, 0) + expense["amount"]

    if not report:
        print("Немає витрат для звіту.")
        return

    print("\nЗвіт за категоріями:")
    for category, total in report.items():
        print(f"{category}: {total:.2f} грн")
    print()


# -------------------- Головна програма --------------------

def main():
    data = load_data()

    print("👋 Вітаємо у 'Фінансовому трекері студента'!")
    print("Введіть 'допомога' для перегляду команд.\n")

    while True:
        command = input(">>> ").lower()

        if command == "допомога":
            print_help()

        elif command == "встановити бюджет":
            set_budget(data)

        elif command == "додати витрату":
            add_expense(data)

        elif command == "показати витрати":
            show_expenses(data)

        elif command == "витрати за дату":
            expenses_by_date(data)

        elif command == "витрати за період":
            expenses_by_period(data)

        elif command == "витрати за категорією":
            expenses_by_category(data)

        elif command == "залишок":
            show_balance(data)

        elif command == "звіт за категоріями":
            category_report(data)

        elif command == "вийти":
            print("До побачення!")
            break

        else:
            print("Невідома команда. Введіть 'допомога'.")


if __name__ == "__main__":
    main()

