# =====================================================
# test_tracker.py — АВТОМАТИЧЕСКИЕ ТЕСТЫ
# =====================================================
# Тест — маленькая функция, которая проверяет: "код работает так, как я жду?"
#
# Правила pytest:
#   1) файл называется test_что-то.py
#   2) каждая функция-тест называется test_что-то
#   3) внутри пишем assert условие:
#        условие верно  -> тест пройден (зелёная точка)
#        условие ложно  -> тест упал (красная F) и pytest покажет, что не так
#
# Запуск в терминале:  python -m pytest -v
#
# tmp_path — "подарок" от pytest: каждому тесту даётся своя временная папка.
# Тесты сохраняют файлы туда и НЕ трогают твой настоящий expenses.json.

import pytest

from tracker import Transaction, Tracker


# -----------------------------------------------------
# Помощник: трекер с тремя тратами
# -----------------------------------------------------
# Имя НЕ начинается с test_, поэтому pytest не считает это тестом.
# Его вызывают сами тесты, чтобы не писать одно и то же много раз.
def make_tracker(tmp_path):
    tracker = Tracker(tmp_path / "test.json")
    tracker.add(Transaction("2026-11-27", "Еда", 450, "Продукты"))
    tracker.add(Transaction("2026-10-15", "Транспорт", 30, "Метро"))
    tracker.add(Transaction("2026-11-03", "Еда", 220, "Кафе"))
    return tracker


# -----------------------------------------------------
# Transaction
# -----------------------------------------------------
def test_transaction_str():
    t = Transaction("2026-11-27", "Еда", 450, "Продукты")
    assert str(t) == "2026-11-27 | Еда | 450 | Продукты"


def test_transaction_to_dict():
    t = Transaction("2026-11-27", "Еда", 450, "Продукты")
    assert t.to_dict() == {
        "date": "2026-11-27",
        "category": "Еда",
        "amount": 450,
        "comment": "Продукты",
    }


# -----------------------------------------------------
# Подсчёты
# -----------------------------------------------------
def test_total(tmp_path):
    assert make_tracker(tmp_path).total() == 700        # 450 + 30 + 220


def test_total_empty(tmp_path):
    assert Tracker(tmp_path / "empty.json").total() == 0


def test_by_category(tmp_path):
    assert make_tracker(tmp_path).by_category() == {"Еда": 670, "Транспорт": 30}


def test_largest(tmp_path):
    assert make_tracker(tmp_path).largest().comment == "Продукты"


def test_largest_empty(tmp_path):
    # в пустом трекере искать нечего — должен вернуться None, а не ошибка
    assert Tracker(tmp_path / "empty.json").largest() is None


def test_filter_by_category(tmp_path):
    result = make_tracker(tmp_path).filter_by_category("Еда")
    assert len(result) == 2
    assert result[0].comment == "Продукты"
    assert result[1].comment == "Кафе"


def test_filter_unknown_category(tmp_path):
    assert make_tracker(tmp_path).filter_by_category("Здоровье") == []


# -----------------------------------------------------
# Удаление и изменение
# -----------------------------------------------------
def test_delete(tmp_path):
    tracker = make_tracker(tmp_path)
    removed = tracker.delete(1)                 # удаляем "Метро"
    assert removed.comment == "Метро"
    assert len(tracker.transactions) == 2
    assert tracker.total() == 670


def test_delete_wrong_index(tmp_path):
    # pytest.raises — "тут ДОЛЖНА случиться ошибка IndexError".
    # Если ошибки не будет — тест упадёт
    with pytest.raises(IndexError):
        make_tracker(tmp_path).delete(99)


def test_edit(tmp_path):
    tracker = make_tracker(tmp_path)
    tracker.edit(0, "2026-11-28", "Еда", 500, "Супермаркет")
    t = tracker.transactions[0]
    assert t.date == "2026-11-28"
    assert t.amount == 500
    assert t.comment == "Супермаркет"


# -----------------------------------------------------
# Сортировка
# -----------------------------------------------------
def test_sorted_by_date(tmp_path):
    dates = [t.date for t in make_tracker(tmp_path).sorted_by_date()]
    assert dates == ["2026-10-15", "2026-11-03", "2026-11-27"]


def test_sorted_by_amount(tmp_path):
    amounts = [t.amount for t in make_tracker(tmp_path).sorted_by_amount()]
    assert amounts == [450, 220, 30]


def test_sorting_does_not_change_original(tmp_path):
    # sorted() возвращает НОВЫЙ список, исходный порядок остаётся прежним
    tracker = make_tracker(tmp_path)
    tracker.sorted_by_amount()
    assert tracker.transactions[0].comment == "Продукты"


# -----------------------------------------------------
# Месячный лимит
# -----------------------------------------------------
def test_month_total(tmp_path):
    tracker = make_tracker(tmp_path)
    assert tracker.month_total("2026-11") == 670    # только ноябрь: 450 + 220
    assert tracker.month_total("2026-10") == 30     # только октябрь


def test_no_limit_never_over(tmp_path):
    # лимит не задан — превысить его нельзя
    assert make_tracker(tmp_path).is_over_limit("2026-11") is False


def test_over_limit(tmp_path):
    tracker = make_tracker(tmp_path)
    tracker.set_limit(600)
    assert tracker.is_over_limit("2026-11") is True     # 670 > 600
    assert tracker.is_over_limit("2026-10") is False    # 30 < 600


def test_limit_exactly_equal_is_not_over(tmp_path):
    # граничный случай: потратили ровно лимит — это ещё НЕ превышение
    tracker = make_tracker(tmp_path)
    tracker.set_limit(670)
    assert tracker.is_over_limit("2026-11") is False


# -----------------------------------------------------
# Сохранение и загрузка
# -----------------------------------------------------
def test_save_and_load(tmp_path):
    tracker = make_tracker(tmp_path)
    tracker.set_limit(1000)
    tracker.save()

    # Создаём НОВЫЙ трекер с тем же файлом и загружаем
    loaded = Tracker(tmp_path / "test.json")
    loaded.load()
    assert len(loaded.transactions) == 3
    assert loaded.total() == 700
    assert loaded.monthly_limit == 1000


def test_load_missing_file(tmp_path):
    # файла нет — программа не падает, список пустой
    tracker = Tracker(tmp_path / "nothing.json")
    tracker.load()
    assert tracker.transactions == []


def test_load_broken_file(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("абракадабра", encoding="utf-8")    # специально портим файл
    tracker = Tracker(path)
    tracker.load()                                      # не должно упасть
    assert tracker.transactions == []


def test_load_old_format(tmp_path):
    # старый формат файла (до лимита) — просто список трат
    path = tmp_path / "old.json"
    path.write_text(
        '[{"date": "2026-11-01", "category": "Еда", "amount": 100, "comment": "Хлеб"}]',
        encoding="utf-8",
    )
    tracker = Tracker(path)
    tracker.load()
    assert len(tracker.transactions) == 1
    assert tracker.monthly_limit is None