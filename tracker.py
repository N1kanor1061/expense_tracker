# =====================================================
# tracker.py — "МОЗГИ" ТРЕКЕРА РАСХОДОВ
# =====================================================
# Здесь только логика: как хранить траты, считать, сортировать, сохранять.
# Здесь НЕТ ни одного input() — с пользователем разговаривает main.py.
# Поэтому этот файл легко проверять тестами (test_tracker.py).

import json

# Список категорий, из которых пользователь выбирает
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
        """Трата -> словарь (чтобы сохранить в JSON)."""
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

    # ===== ИЗМЕНЕНО: путь к файлу теперь передаётся при создании =====
    # file_path="expenses.json" — значение по умолчанию.
    # Программа создаёт Tracker() и пишет в expenses.json,
    # а тесты создают Tracker("временный_файл.json") и НЕ трогают твои настоящие траты.
    def __init__(self, file_path="expenses.json"):
        self.file_path = file_path
        self.transactions = []
        self.monthly_limit = None       # None = "лимит не задан"

    # ---------- добавить / удалить / изменить ----------
    def add(self, transaction):
        self.transactions.append(transaction)

    def delete(self, index):
        # pop(index) вынимает элемент из списка по индексу и возвращает его
        removed = self.transactions.pop(index)
        self.save()
        return removed

    def edit(self, index, date, category, amount, comment):
        t = self.transactions[index]
        t.date = date
        t.category = category
        t.amount = amount
        t.comment = comment
        self.save()

    # ---------- считаем ----------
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

    # ---------- сортировка ----------
    def sorted_by_date(self):
        # lambda t: t.date — "у траты t возьми дату"
        # Даты вида "2026-11-27" сортируются правильно как строки: год -> месяц -> день
        return sorted(self.transactions, key=lambda t: t.date)

    def sorted_by_amount(self):
        # reverse=True — самые дорогие сверху
        return sorted(self.transactions, key=lambda t: t.amount, reverse=True)

    # ---------- месячный лимит ----------
    def set_limit(self, limit):
        self.monthly_limit = limit      # число или None (убрать лимит)
        self.save()

    def month_total(self, month):
        # month выглядит как "2026-11"; "2026-11-27".startswith("2026-11") -> True
        result = 0
        for t in self.transactions:
            if t.date.startswith(month):
                result = result + t.amount
        return result

    def is_over_limit(self, month):
        if self.monthly_limit is None:
            return False
        return self.month_total(month) > self.monthly_limit

    # ---------- сохранение / загрузка ----------
    def save(self):
        transactions = []
        for t in self.transactions:
            transactions.append(t.to_dict())
        data = {
            "monthly_limit": self.monthly_limit,
            "transactions": transactions,
        }
        # ИЗМЕНЕНО: self.file_path вместо общей переменной FILE
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self):
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Поддерживаем оба формата: старый (просто список) и новый (словарь)
            if isinstance(data, list):
                items = data
                limit = None
            else:
                items = data["transactions"]
                limit = data.get("monthly_limit")

            transactions = []
            for d in items:
                t = Transaction(d["date"], d["category"], d["amount"], d["comment"])
                transactions.append(t)
            self.transactions = transactions
            self.monthly_limit = limit
        except FileNotFoundError:
            # Первый запуск: файла ещё нет — это нормально
            return
        except (json.JSONDecodeError, KeyError, TypeError):
            print("Внимание: файл с данными повреждён, начинаем с пустого списка")
            self.transactions = []
            self.monthly_limit = None