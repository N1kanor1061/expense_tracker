# =====================================================
# main.py — ОБЩЕНИЕ С ПОЛЬЗОВАТЕЛЕМ
# =====================================================
# Здесь: ввод с клавиатуры, пункты меню и главный цикл.
# Вся логика (хранить, считать, сохранять) лежит в tracker.py.
#
# Запуск:  python main.py

from datetime import datetime   # встроенный модуль для работы с датами

# ===== НОВОЕ: подключаем классы и список категорий из соседнего файла tracker.py =====
# "из файла tracker возьми Transaction, Tracker и CATEGORIES"
# Пишем tracker, а не tracker.py — расширение не указывается
from tracker import Transaction, Tracker, CATEGORIES


# -----------------------------------------------------
# ВВОД С ПРОВЕРКОЙ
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
            continue                    # continue — сразу на новый круг

        number = int(text)
        if number < 1 or number > len(CATEGORIES):
            print(f"  ✘ Номер должен быть от 1 до {len(CATEGORIES)}")
            continue

        return CATEGORIES[number - 1]   # человек ввёл 1, а в списке это индекс 0


def input_amount():
    while True:
        # replace(",", ".") — разрешаем писать и "12,5", и "12.5"
        text = input("Сумма: ").strip().replace(",", ".")

        try:
            amount = float(text)        # "сто" -> ValueError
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
# ПУНКТЫ МЕНЮ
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


# ===== предупреждение о лимите =====
def check_limit(tracker, date):
    """Если в месяце этой даты лимит превышен — печатает предупреждение."""
    month = date[:7]                    # "2026-11-27"[:7] -> "2026-11" (первые 7 символов)
    if tracker.is_over_limit(month):
        spent = tracker.month_total(month)
        over = spent - tracker.monthly_limit
        print(f"⚠ ВНИМАНИЕ! Лимит на {month} превышен: "
              f"потрачено {spent} из {tracker.monthly_limit} (перерасход {over})")


def menu_add(tracker):
    """1. Добавить трату."""
    new_transaction = input_transaction()
    tracker.add(new_transaction)
    tracker.save()                      # сразу сохраняем в файл
    print("✔ Добавлено:", new_transaction)
    check_limit(tracker, new_transaction.date)


# ===== история с выбором сортировки =====
def menu_history(tracker):
    """2. Показать все траты."""
    print("Как показать?")
    print("  1. Как добавлял")
    print("  2. По дате (от старых к новым)")
    print("  3. По сумме (от дорогих к дешёвым)")
    choice = input("Выбор: ").strip()

    if choice == "2":
        show_transactions(tracker.sorted_by_date())
    elif choice == "3":
        show_transactions(tracker.sorted_by_amount())
    else:
        # 1 или что угодно другое — показываем как есть
        show_transactions(tracker.transactions)


def menu_summary(tracker):
    """3. Общая сумма и разбивка по категориям."""
    print("Всего потрачено:", tracker.total())
    print("По категориям:")
    for category, amount in tracker.by_category().items():
        print(" ", category, ":", amount)

    # Показываем лимит текущего месяца, если он задан
    if tracker.monthly_limit is not None:
        this_month = datetime.now().strftime("%Y-%m")   # например "2026-11"
        spent = tracker.month_total(this_month)
        left = tracker.monthly_limit - spent
        print()
        print(f"Лимит на {this_month}: {tracker.monthly_limit}")
        print(f"Потрачено в этом месяце: {spent}")
        if left >= 0:
            print(f"Осталось: {left}")
        else:
            print(f"⚠ Перерасход: {-left}")


def menu_largest(tracker):
    """4. Самая крупная трата."""
    biggest = tracker.largest()
    if biggest is None:
        print("Трат пока нет.")
    else:
        print("Самая крупная:", biggest)


def menu_filter(tracker):
    """5. Траты одной категории."""
    category = input_category()         # тот же выбор из списка по номеру, что и при добавлении
    show_transactions(tracker.filter_by_category(category))


# ===== выбрать трату по номеру =====
def choose_transaction(tracker):
    """Показывает траты с номерами и возвращает индекс выбранной (или None)."""
    if len(tracker.transactions) == 0:
        print("Трат пока нет.")
        return None

    # Печатаем с номерами от 1: людям привычнее, чем с 0
    for number, t in enumerate(tracker.transactions, start=1):
        print(f"  {number}. {t}")

    while True:
        text = input("Номер траты (0 — отмена): ").strip()
        if not text.isdigit():
            print("  ✘ Введи номер цифрой")
            continue
        number = int(text)
        if number == 0:
            return None                         # пользователь передумал
        if number > len(tracker.transactions):
            print(f"  ✘ Номер должен быть от 1 до {len(tracker.transactions)}")
            continue
        return number - 1                       # номер 1 -> индекс 0


# ===== пункт меню "Удалить" =====
def menu_delete(tracker):
    """6. Удалить трату."""
    index = choose_transaction(tracker)
    if index is None:                           # трат нет или нажали 0
        print("Отменено.")
        return
    removed = tracker.delete(index)
    print("✔ Удалено:", removed)


# ===== пункт меню "Изменить" =====
def menu_edit(tracker):
    """7. Изменить трату."""
    index = choose_transaction(tracker)
    if index is None:
        print("Отменено.")
        return
    print("Введи новые данные для этой траты:")
    # Используем те же функции ввода с проверкой, что и при добавлении
    date = input_date()
    category = input_category()
    amount = input_amount()
    comment = input_comment()
    tracker.edit(index, date, category, amount, comment)
    print("✔ Изменено:", tracker.transactions[index])
    check_limit(tracker, date)


# ===== пункт меню "Месячный лимит" =====
def menu_limit(tracker):
    """8. Установить или убрать месячный лимит."""
    if tracker.monthly_limit is None:
        print("Сейчас лимит не задан.")
    else:
        print("Сейчас лимит:", tracker.monthly_limit)

    while True:
        text = input("Новый лимит на месяц (0 — убрать лимит): ").strip().replace(",", ".")
        try:
            limit = float(text)
        except ValueError:
            print("  ✘ Введи число, например 20000")
            continue
        if limit < 0:
            print("  ✘ Лимит не может быть отрицательным")
            continue
        break                           # ввод правильный — выходим из цикла

    if limit == 0:
        tracker.set_limit(None)
        print("✔ Лимит убран")
    else:
        tracker.set_limit(limit)
        print("✔ Лимит установлен:", limit)


# -----------------------------------------------------
# ГЛАВНОЕ МЕНЮ
# -----------------------------------------------------
def main():
    tracker = Tracker()
    tracker.load()                      # подтягиваем траты из файла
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
        print("6. Удалить трату")
        print("7. Изменить трату")
        print("8. Месячный лимит")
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
        elif choice == "6":
            menu_delete(tracker)
        elif choice == "7":
            menu_edit(tracker)
        elif choice == "8":
            menu_limit(tracker)
        elif choice == "0":
            print("Пока! Все траты сохранены.")
            break                       # выходим из цикла -> программа заканчивается
        else:
            print("Нет такого пункта, попробуй ещё раз")


# -----------------------------------------------------
# ЗАПУСК ПРОГРАММЫ
# -----------------------------------------------------
# ===== НОВОЕ: "предохранитель" =====
# __name__ == "__main__" бывает, только когда файл запустили НАПРЯМУЮ (▶ или python main.py).
# Если же файл кто-то подключит через import, меню само не запустится.
if __name__ == "__main__":
    main()