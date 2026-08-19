import json

with open('skins_db.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Тип данных: {type(data)}")

if isinstance(data, dict):
    print(f"Ключи: {list(data.keys())[:10]}")
    if 'data' in data:
        print(f"Длина data: {len(data['data'])}")
        if data['data']:
            print(f"Первый элемент: {data['data'][0]}")
elif isinstance(data, list):
    print(f"Длина списка: {len(data)}")
    if data:
        print(f"Первый элемент: {data[0]}")