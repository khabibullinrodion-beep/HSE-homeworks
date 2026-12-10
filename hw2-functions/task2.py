"""
Задание 2. Уникальные рекламодатели.
"""


def unique_advertisers(campaign_ids: list[str]) -> list[str]:
    """
    campaign_ids - список ID кампаний вида "ADV07-014": рекламодатель
    ("ADV07") и номер кампании ("014") через дефис.

    Вернуть список рекламодателей без повторов, в порядке их ПЕРВОГО
    появления в campaign_ids. Пустой список на входе -> пустой список.

    Пример:
        unique_advertisers(["ADV07-014", "ADV01-002", "ADV07-015", "ADV03-009"])
        -> ["ADV07", "ADV01", "ADV03"]
    """
    result = []
    seen = set()
    for campaign_id in campaign_ids:
        advertiser = campaign_id.split("-", 1)[0]
        if advertiser not in seen:
            seen.add(advertiser)
            result.append(advertiser)
    return result


if __name__ == "__main__":
    sample = ["ADV07-014", "ADV01-002", "ADV07-015", "ADV03-009", "ADV01-003"]
    print(unique_advertisers(sample))
