# =====================================================
# ТРЕКЕР РАСХОДОВ
# =====================================================

import json
from datetime import datetime  # ===== НОВОЕ: встроенный модуль для работы с датами

FILE = "expenses.json"

# ===== НОВОЕ: список категорий, из которых пользователь выбирает
CATEGORIES = ["Еда", "Транспорт", "Жильё", "Развлечения", "Здоровье", "Другое"]


# -----------------------------------------------------
# Класс Transaction — одна трата
# -----------------------------------------------------
class Transaction:

    def __init__(self, date, category, amount, comment):
        self.date = date
        self.category = category
        self.amount = amount
        self.comment = comment

    def __str__(self):
        return f"{self.date} | {self.category} | {self.amount} | {self.comment}"

    def to_dict(self):
        return {
            "date": self.date,
            "category": self.category,
            "amount": self.amount,
            "comment": self.comment,
        }


# -----------------------------------------------------
# Класс Tracker — тетрадка со всеми тратами
# -----------------------------------------------------
class Tracker:

    def __init__(self):
        self.transactions = []

    def add(self, transaction):
        self.transactions.append(transaction)

    def total(self):
        result = 0
        for t in self.transactions:
            result = result + t.amount
        return result

    def by_category(self):
        result = {}
        for t in self.transactions:
            if t.category in result:
                result[t.category] = result[t.category] + t.amount
            else:
                result[t.category] = t.amount
        return result

    def largest(self):
        if len(self.transactions) == 0:
            return None
        biggest = self.transactions[0]
        for t in self.transactions:
            if t.amount > biggest.amount:
                biggest = t
        return biggest

    def filter_by_category(self, category):
        result = []
        for t in self.transactions:
            if t.category == category:
                result.append(t)
        return result

    def save(self):
        data = []
        for t in self.transactions:
            data.append(t.to_dict())
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self):
        try:
            with open(FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            return
        except json.JSONDecodeError:
            print("Внимание: файл с данными повреждён, начинаем с пустого списка")
            return

        self.transactions = []
        for d in data:
            t = Transaction(d["date"], d["category"], d["amount"], d["comment"])
            self.transactions.append(t)


# -----------------------------------------------------
# ===== НОВОЕ: ВВОД С ПРОВЕРКОЙ
# -----------------------------------------------------
# Каждая функция спрашивает одно поле.
# Схема у всех одинаковая:
#   while True:          — спрашиваем по кругу
#       спросить
#       если ответ хороший -> return (выходим из функции с ответом)
#       если плохой        -> печатаем ошибку, и цикл спрашивает снова
# Поэтому неправильный ввод НЕ роняет программу.


def input_date():
    while True:
        text = input("Дата (ГГГГ-ММ-ДД, Enter = сегодня): ").strip()

        if text == "":
            # Пользователь просто нажал Enter — берём сегодняшнюю дату
            return datetime.now().strftime("%Y-%m-%d")

        try:
            # strptime пробует прочитать текст как дату по шаблону
            # %Y — год, %m — месяц, %d — день. Не похоже на дату -> ValueError
            datetime.strptime(text, "%Y-%m-%d")
            return text
        except ValueError:
            print("  ✘ Неверная дата. Пример: 2026-11-27")


def input_category():
    # Печатаем список с номерами: 1. Еда, 2. Транспорт ...
    # enumerate(..., start=1) даёт пары (номер, название), нумерация с 1
    for number, name in enumerate(CATEGORIES, start=1):
        print(f"  {number}. {name}")

    while True:
        text = input("Номер категории: ").strip()

        # isdigit() — "состоит только из цифр?" Защита от "abc" и "-1"
        if not text.isdigit():
            print("  ✘ Введи номер цифрой")
            continue  # continue — сразу на новый круг

        number = int(text)
        if number < 1 or number > len(CATEGORIES):
            print(f"  ✘ Номер должен быть от 1 до {len(CATEGORIES)}")
            continue

        return CATEGORIES[number - 1]  # человек ввёл 1, а в списке это индекс 0


def input_amount():
    while True:
        # replace(",", ".") — разрешаем писать и "12,5", и "12.5"
        text = input("Сумма: ").strip().replace(",", ".")

        try:
            amount = float(text)  # "сто" -> ValueError
        except ValueError:
            print("  ✘ Сумма должна быть числом, например 450 или 12.5")
            continue

        if amount <= 0:
            print("  ✘ Сумма должна быть больше нуля")
            continue

        return amount


def input_comment():
    # Комментарий может быть любым, даже пустым — проверять нечего
    return input("Комментарий (можно пусто): ").strip()


def input_transaction():
    """Спрашивает все 4 поля по очереди и собирает из них трату."""
    date = input_date()
    category = input_category()
    amount = input_amount()
    comment = input_comment()
    return Transaction(date, category, amount, comment)


# -----------------------------------------------------
# ===== НОВОЕ: ПУНКТЫ МЕНЮ
# -----------------------------------------------------
# Каждый пункт меню — отдельная маленькая функция.
# Все получают tracker (нашу тетрадку) и что-то с ней делают.


def show_transactions(transactions):
    """Печатает список трат. Если пусто — так и пишет."""
    if len(transactions) == 0:
        print("Пока пусто.")
        return
    for t in transactions:
        print(" ", t)


def menu_add(tracker):
    """1. Добавить трату."""
    new_transaction = input_transaction()
    tracker.add(new_transaction)
    tracker.save()  # сразу сохраняем в файл
    print("✔ Добавлено:", new_transaction)


def menu_history(tracker):
    """2. Показать все траты."""
    show_transactions(tracker.transactions)


def menu_summary(tracker):
    """3. Общая сумма и разбивка по категориям."""
    print("Всего потрачено:", tracker.total())
    print("По категориям:")
    for category, amount in tracker.by_category().items():
        print(" ", category, ":", amount)


def menu_largest(tracker):
    """4. Самая крупная трата."""
    biggest = tracker.largest()
    if biggest is None:
        print("Трат пока нет.")
    else:
        print("Самая крупная:", biggest)


def menu_filter(tracker):
    """5. Траты одной категории."""
    category = (
        input_category()
    )  # тот же выбор из списка по номеру, что и при добавлении
    show_transactions(tracker.filter_by_category(category))


# -----------------------------------------------------
# ===== НОВОЕ: ГЛАВНОЕ МЕНЮ
# -----------------------------------------------------
def main():
    tracker = Tracker()
    tracker.load()  # подтягиваем траты из файла
    print("=== Трекер расходов ===")
    print("Загружено трат:", len(tracker.transactions))

    # while True — карусель: крутится, пока не встретит break
    while True:
        print()
        print("1. Добавить трату")
        print("2. История")
        print("3. Сводка по категориям")
        print("4. Самая крупная трата")
        print("5. Траты одной категории")
        print("0. Выход")

        choice = input("Выбери действие: ").strip()

        if choice == "1":
            menu_add(tracker)
        elif choice == "2":
            menu_history(tracker)
        elif choice == "3":
            menu_summary(tracker)
        elif choice == "4":
            menu_largest(tracker)
        elif choice == "5":
            menu_filter(tracker)
        elif choice == "0":
            print("Пока! Все траты сохранены.")
            break  # выходим из цикла -> программа заканчивается
        else:
            print("Нет такого пункта, попробуй ещё раз")


# -----------------------------------------------------
# ЗАПУСК ПРОГРАММЫ
# -----------------------------------------------------
# Эта строка — "кнопка старт". Всё, что выше, только описывает,
# что программа умеет. А main() её запускает.
main()
