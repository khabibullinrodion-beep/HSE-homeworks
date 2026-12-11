"""
Задание 9*. Курс последнего рабочего дня.

Банк публикует курсы только по рабочим дням (data/fx_rates_business.csv, столбцы как в
задании 4: date, currency, units_per_gbp), а магазин продаёт и в выходные. Работаете с
выгрузкой orders (столбцы - как в задании 1).
"""

import pandas as pd


def to_gbp_asof(orders: pd.DataFrame, fx_rates: pd.DataFrame) -> pd.DataFrame:
    """
    Переведите цены в фунты по последнему опубликованному курсу на дату счёта (в тот же день
    или раньше). Если такого курса нет - NaN. GBP не пересчитывается. Верните копию orders с
    новым столбцом price_gbp, число и порядок строк - как в orders, индекс тот же.

    Пример: курс EUR опубликован в пятницу 2010-07-02 (1.2), счёт в воскресенье 2010-07-04 на
    12.0 EUR -> price_gbp 10.0.
    """
    rows = orders[["invoice_date", "currency"]].reset_index(drop=True)
    rows["date"] = rows.pop("invoice_date").dt.normalize().astype("datetime64[ns]")
    rows["currency"] = rows["currency"].astype("str")
    rows = rows.dropna(subset=["date", "currency"]).sort_values("date", kind="stable")

    rates = fx_rates.assign(
        date=fx_rates["date"].astype("datetime64[ns]"),
        currency=fx_rates["currency"].astype("str"),
    ).dropna(subset=["date", "currency"]).sort_values("date", kind="stable")

    matched = pd.merge_asof(rows.reset_index(names="row"), rates, on="date", by="currency")
    units = matched.set_index("row")["units_per_gbp"].reindex(range(len(orders))).to_numpy()
    price = orders["price"]
    gbp = orders["currency"].eq("GBP").fillna(False)
    return orders.assign(price_gbp=price.where(gbp, price / units))


if __name__ == "__main__":
    # Готовый код запуска - менять не нужно.
    from pathlib import Path

    DATA = Path(__file__).parent / "data"
    orders = pd.read_csv(
        DATA / "orders_iso.csv",
        dtype={"invoice": "str", "stock_code": "str", "customer_id": "Int64"},
        parse_dates=["invoice_date", "loaded_at"],
    )
    fx_rates = pd.read_csv(DATA / "fx_rates_business.csv", parse_dates=["date"])
    converted = to_gbp_asof(orders, fx_rates)
    weekend = converted["invoice_date"].dt.day_of_week >= 5
    print(converted[weekend & (converted["currency"] != "GBP")][["invoice", "price", "currency", "price_gbp"]].head())
