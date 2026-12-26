"""Курсовая работа: экономический симулятор управления малым предприятием."""
import json
import random
from dataclasses import dataclass, field, asdict

SAVE_FILE = "save.json"
MONTHS = 12
RENT = 30_000          # аренда в месяц
SALARY = 25_000        # зарплата одного работника
UNIT_COST = 100        # себестоимость материалов на единицу
CAPACITY = 250         # выпуск одного работника в месяц
BASE_DEMAND = 800      # спрос при базовой цене
BASE_PRICE = 250
TAX = 0.06             # налог с выручки (УСН «доходы»)
LOAN_RATE = 0.02       # проценты по кредиту в месяц


@dataclass
class Company:
    money: float = 200_000
    workers: int = 2
    stock: int = 0
    reputation: float = 1.0
    loan: float = 0
    month: int = 1
    history: list = field(default_factory=list)

    def demand(self, price, ads):
        """Спрос зависит от цены, рекламы, репутации и случайности."""
        price_factor = (BASE_PRICE / price) ** 1.5
        ad_factor = 1 + min(ads / 100_000, 0.5)
        return int(BASE_DEMAND * price_factor * ad_factor
                   * self.reputation * random.uniform(0.85, 1.15))

    def simulate(self, price, produce, ads):
        """Расчёт одного месяца. Возвращает отчёт."""
        produce = min(produce, self.workers * CAPACITY)
        materials = produce * UNIT_COST
        self.stock += produce
        demand = self.demand(price, ads)
        sold = min(demand, self.stock)
        self.stock -= sold
        revenue = sold * price
        costs = (materials + ads + RENT + self.workers * SALARY
                 + self.loan * LOAN_RATE + revenue * TAX)
        profit = revenue - costs
        self.money += profit

        # нехватка товара снижает репутацию, полное удовлетворение спроса повышает
        change = -0.05 if demand > sold else 0.03
        self.reputation = max(0.5, min(1.5, self.reputation + change))

        report = dict(month=self.month, produced=produce, demand=demand,
                      sold=sold, revenue=revenue, costs=costs, profit=profit)
        self.history.append(report)
        self.month += 1
        return report


def ask_int(text, low=0, high=10**9):
    """Ввод целого числа с проверкой."""
    while True:
        try:
            value = int(input(text))
            if low <= value <= high:
                return value
            print(f"Введите число от {low} до {high}.")
        except ValueError:
            print("Ошибка: нужно целое число.")


def show_status(c):
    print(f"\n=== Месяц {c.month} из {MONTHS} ===")
    print(f"Деньги: {c.money:,.0f} руб. | Кредит: {c.loan:,.0f} руб.")
    print(f"Работники: {c.workers} | Склад: {c.stock} шт. | Репутация: {c.reputation:.2f}")


def show_report(r):
    print("\n--- Итоги месяца ---")
    print(f"Произведено: {r['produced']} | Спрос: {r['demand']} | Продано: {r['sold']}")
    print(f"Выручка: {r['revenue']:,.0f} | Расходы: {r['costs']:,.0f}")
    print(f"Прибыль: {r['profit']:,.0f} руб.")


def manage_staff(c):
    c.workers = ask_int(f"Сколько работников оставить (1-20, сейчас {c.workers}): ", 1, 20)


def manage_loan(c):
    choice = ask_int("1 - взять кредит, 2 - погасить, 0 - отмена: ", 0, 2)
    if choice == 1:
        amount = ask_int("Сумма (лимит долга 500000): ", 0, int(500_000 - c.loan))
        c.loan += amount
        c.money += amount
    elif choice == 2:
        limit = int(max(0, min(c.loan, c.money)))
        amount = ask_int(f"Сумма (до {limit}): ", 0, limit)
        c.loan -= amount
        c.money -= amount


def save(c):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(asdict(c), f, ensure_ascii=False)
    print("Игра сохранена.")


def load(c):
    try:
        with open(SAVE_FILE, encoding="utf-8") as f:
            print("Игра загружена.")
            return Company(**json.load(f))
    except (OSError, ValueError, TypeError):
        print("Сохранение не найдено или повреждено.")
        return c


def next_month(c):
    price = ask_int("Цена товара (руб.): ", 1, 10_000)
    produce = ask_int(f"Объём производства (до {c.workers * CAPACITY}): ", 0, c.workers * CAPACITY)
    ads = ask_int("Бюджет на рекламу (руб.): ", 0, 1_000_000)
    show_report(c.simulate(price, produce, ads))


def final_results(c):
    total = sum(r["profit"] for r in c.history)
    print("\n=== Итоги игры ===")
    for r in c.history:
        print(f"Месяц {r['month']:>2}: прибыль {r['profit']:>12,.0f}")
    print(f"Общая прибыль: {total:,.0f} руб.")
    print(f"Капитал за вычетом долга: {c.money - c.loan:,.0f} руб.")


def main():
    company = Company()
    print("СИМУЛЯТОР МАЛОГО ПРЕДПРИЯТИЯ")
    while company.month <= MONTHS and company.money >= 0:
        show_status(company)
        print("1-Следующий месяц  2-Персонал  3-Кредит  4-Сохранить  5-Загрузить  0-Выход")
        choice = ask_int("Ваш выбор: ", 0, 5)
        if choice == 0:
            break
        if choice == 1:
            next_month(company)
        elif choice == 2:
            manage_staff(company)
        elif choice == 3:
            manage_loan(company)
        elif choice == 4:
            save(company)
        else:
            company = load(company)
    if company.money < 0:
        print("\nБАНКРОТСТВО!")
    final_results(company)


if __name__ == "__main__":
    main()
