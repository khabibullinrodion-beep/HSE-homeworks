"""
Задание 6. Сегменты клиентов.

Работаете с чистыми продажами sales (столбцы - как в задании 3) и справочником клиентов
customers (data/customers.csv): customer_id, email, segment, signup_date, updated_at (datetime64).
Когда профиль клиента меняется, в справочник дописывается новая строка с тем же customer_id,
актуальна строка с самым поздним updated_at. Порядок строк в справочнике произвольный.
"""

import pandas as pd


def latest_profiles(customers: pd.DataFrame) -> pd.DataFrame:
    """
    Оставьте для каждого клиента одну, актуальную строку. Верните DataFrame с теми же
    столбцами, по возрастанию customer_id, индекс 0, 1, 2, ...

    Пример: у клиента 5 строки с segment "retail" (updated_at 2010-01-10) и "vip"
    (updated_at 2010-06-01) -> остаётся строка "vip".
    """
    newest_first = customers.sort_values("updated_at", ascending=False, kind="stable")
    latest = newest_first.drop_duplicates(subset="customer_id", keep="first")
    return latest.sort_values("customer_id", ignore_index=True)


def segment_report(sales: pd.DataFrame, customers: pd.DataFrame) -> pd.DataFrame:
    """
    Соберите отчёт по актуальным сегментам клиентов (как в latest_profiles). Продажи без
    customer_id отнесите к сегменту "guest", продажи клиентов, которых нет в справочнике, -
    к "unknown". Верните DataFrame: индекс - сегмент, строки по убыванию выручки, при
    равенстве - по алфавиту; столбцы:
        "revenue" - выручка (quantity * price);
        "share" - доля выручки сегмента в общей выручке (от 0 до 1);
        "invoices" - число счетов;
        "buyers" - число разных клиентов (у "guest" - 0);
        "aov" - средний чек, средняя сумма одного счёта.

    Пример: клиент 1 (vip) - один счёт на 300, гость - счёт на 100 -> vip: revenue 300,
    share 0.75, invoices 1, buyers 1, aov 300; guest: 100, 0.25, 1, 0, 100.
    """
    profiles = latest_profiles(customers).dropna(subset=["customer_id"])
    segments = profiles.set_index("customer_id")["segment"]
    ids = sales["customer_id"]
    labels = ids.map(segments).astype("str").fillna("unknown").mask(ids.isna(), "guest")
    rows = sales.assign(segment=labels, revenue=sales["quantity"] * sales["price"])

    report = rows.groupby("segment", sort=True, observed=True).agg(
        revenue=("revenue", "sum"),
        invoices=("invoice", "nunique"),
        buyers=("customer_id", "nunique"),
    )
    total_revenue = report["revenue"].sum()
    report["share"] = report["revenue"] / total_revenue if total_revenue else 0.0
    report["aov"] = report["revenue"] / report["invoices"]
    columns = ["revenue", "share", "invoices", "buyers", "aov"]
    return report[columns].sort_values("revenue", ascending=False, kind="stable")


if __name__ == "__main__":
    # Готовый код запуска - менять не нужно.
    from pathlib import Path

    DATA = Path(__file__).parent / "data"
    sales = pd.read_csv(
        DATA / "sales.csv",
        dtype={"invoice": "str", "stock_code": "str", "customer_id": "Int64"},
        parse_dates=["invoice_date"],
    )
    customers = pd.read_csv(DATA / "customers.csv", parse_dates=["signup_date", "updated_at"])
    print(latest_profiles(customers).head())
    print(segment_report(sales, customers))
