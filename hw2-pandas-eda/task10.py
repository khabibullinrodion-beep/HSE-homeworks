"""
Задание 10*. Окупаемость маркетинга по неделям.

Маркетологи ведут затраты в JSON (data/marketing.json): список записей вида
{"week": "2010-03-01", "spend": {"email": 182.34, "search": 1235.45}, "manager": "Ann"},
где week - понедельник недели, spend - затраты в фунтах по каналам. Канала без затрат в неделе
нет в словаре, недели без затрат нет в списке. Продажи sales - как в задании 3.
"""

import json
from pathlib import Path

import pandas as pd


def load_marketing(path: str | Path) -> pd.DataFrame:
    """
    Прочитайте файл затрат. Верните DataFrame в «длинном» виде со столбцами week (datetime64),
    channel (str), spend (float): одна строка - одна пара «неделя, канал» с затратами. Порядок -
    по week, внутри недели - по channel.

    Пример: [{"week": "2010-03-01", "spend": {"search": 100.0, "email": 10.0}, "manager": "Ann"}] ->
    две строки: (2010-03-01, "email", 10.0), (2010-03-01, "search", 100.0).
    """
    with Path(path).open(encoding="utf-8") as file:
        records = json.load(file)

    rows = []
    for record in records:
        for channel, amount in record["spend"].items():
            rows.append((record["week"], channel, amount))

    marketing = pd.DataFrame(rows, columns=["week", "channel", "spend"])
    marketing["week"] = pd.to_datetime(marketing["week"], format="%Y-%m-%d")
    marketing = marketing.astype({"channel": "str", "spend": "float64"})
    return marketing.sort_values(["week", "channel"], ignore_index=True)


def weekly_romi(sales: pd.DataFrame, marketing: pd.DataFrame) -> pd.DataFrame:
    """
    Посчитайте по неделям (с понедельника по воскресенье) выручку, суммарные затраты на
    маркетинг (marketing - результат load_marketing) и ROMI = (выручка - затраты) / затраты.
    Верните DataFrame: индекс - понедельник недели, все недели от первой до последней недели
    в sales по порядку; столбцы revenue, spend, romi. В неделях без продаж revenue = 0,
    в неделях без затрат spend = 0, romi = NaN.

    Пример: неделя 2010-03-01 - выручка 300, затраты 100 -> romi 2.0.
    """
    rows = sales.assign(revenue=sales["quantity"] * sales["price"])
    revenue = rows.set_index("invoice_date")["revenue"]
    weekly_revenue = revenue.resample("W-MON", closed="left", label="left").sum()
    spend = marketing.groupby("week")["spend"].sum().reindex(weekly_revenue.index, fill_value=0)
    romi = (weekly_revenue - spend).div(spend.where(spend.ne(0)))
    return pd.DataFrame({"revenue": weekly_revenue, "spend": spend, "romi": romi})


if __name__ == "__main__":
    # Готовый код запуска - менять не нужно.
    DATA = Path(__file__).parent / "data"
    sales = pd.read_csv(
        DATA / "sales.csv",
        dtype={"invoice": "str", "stock_code": "str", "customer_id": "Int64"},
        parse_dates=["invoice_date"],
    )
    marketing = load_marketing(DATA / "marketing.json")
    print(marketing.head())
    print(weekly_romi(sales, marketing).tail(12))
