MOCK_RESOURCES = [
    {
        "id": 1,
        "name": "Финансовый отчёт за 2025 год",
        "type": "report",
        "description": "Годовой финансовый отчёт компании",
        "content": "Выручка: 10 млн ₴, прибыль: 2.5 млн ₴..."
    },
    {
        "id": 2,
        "name": "План маркетинговой кампании Q2",
        "type": "document",
        "description": "Стратегия продвижения на 2 квартал",
        "content": "Бюджет: 500 тыс. ₴, каналы: соцсети, email..."
    },
    {
        "id": 3,
        "name": "Видеообзор нового продукта",
        "type": "video",
        "description": "Демонстрация функций продукта X",
        "content": "https://example.com/video123.mp4"
    },
    {
        "id": 4,
        "name": "База данных клиентов (выборка)",
        "type": "database",
        "description": "Анонимизированные данные клиентов",
        "content": "[{'id': 101, 'region': 'Киев'}, {'id': 102, 'region': 'Львов'}]"
    },
    {
        "id": 5,
        "name": "Внутренние заметки команды",
        "type": "note",
        "description": "Черновики и идеи для обсуждения",
        "content": "1. Улучшить логин-форму\n2. Добавить dark mode"
    }
]

def get_mock_resource(resource_id: int):
    for res in MOCK_RESOURCES:
        if res["id"] == resource_id:
            return res
    return None