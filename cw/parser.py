import re
import requests

headers = {
    'accept': 'application/json, text/javascript, */*; q=0.01',
    'accept-language': 'ru-BY,ru;q=0.9',
    'referer': 'https://catalog.onliner.by/',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
}

params = {
    'query': 'ddr4',
}

# фильтруем по регулярке
def get_total_gb(name: str):
    match = re.search(r'(?:(\d+)\s*[xх*]\s*)?(\d+)\s*(?:GB|ГБ)\b', name, re.IGNORECASE)
    if match:
        multiplier = int(match.group(1)) if match.group(1) else 1
        gb = int(match.group(2))
        return multiplier * gb
    return None

# поднимаем сессию
with requests.Session() as session:
    session.headers.update(headers)

    response = requests.get(
        'https://catalog.onliner.by/sdapi/catalog.api/search/products',
        params=params
    )

    if response.status_code == 200 and 'application/json' in response.headers.get('Content-Type', ''):
        data = response.json()
        ram_list = []

        for product in data.get('products', []):
            name = product.get('full_name', '')
            prices = product.get('prices')
            total_gb = get_total_gb(name)

            if prices and total_gb:
                price = float(prices['price_min']['amount'])
                price_per_gb = price / total_gb
                ram_list.append({
                    'name': name,
                    'price': price,
                    'gb': total_gb,
                    'price_per_gb': price_per_gb
                })

        ram_list.sort(key=lambda item: item['price_per_gb'])

        for item in ram_list:
            print(
                f"{item['price_per_gb']:>6.2f} BYN/ГБ | "
                f"{item['name'][:55]:<55} | "
                f"{item['price']:>8.2f} BYN ({item['gb']:>2} ГБ)"
            )
    else:
        print("Ошибка: ", response.status_code)
        print(response.text[:300])
