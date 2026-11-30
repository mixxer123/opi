import re
import requests

headers = {
    'accept': 'application/json',
    'accept-language': 'ru-BY,ru;q=0.9,be-BY;q=0.8,be;q=0.7,ru-RU;q=0.6',
    'referer': 'https://www.kufar.by/',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
}

params = {
    'cat': '16010',
    'lang': 'ru',
    'query': 'ddr4',
    'size': '200',
    'sort': 'lst.d',
}

def get_total_gb(title: str):
    # 1. явно указаны гб
    m = re.search(r'(?:(\d+)\s*[xх*]\s*)?(\d+)\s*(?:GB|ГБ)\b', title, re.IGNORECASE)
    if m:
        mult = int(m.group(1)) if m.group(1) else 1
        return mult * int(m.group(2))

    # 2. указан только комплект без гб
    m_kit = re.search(r'\b(\d+)\s*[xх*]\s*(\d+)\b', title, re.IGNORECASE)
    if m_kit:
        return int(m_kit.group(1)) * int(m_kit.group(2))

    return None

all_ram = []
page = 1

# поднимаем сессию
with requests.Session() as session:
    session.headers.update(headers)

    while True:
        response = session.get(
            'https://api.kufar.by/search-api/v2/search/rendered-paginated',
            params=params
        )

        if response.status_code != 200:
            print(f"Остановочка. стр. {page}")
            print("Ошибка: ", response.status_code)
            print(response.text[:300])
            break

        data = response.json()
        ads = data.get('ads', [])
        if not ads:
            break

        for ad in ads: # "ads": [{...}, {...}]
            title = ad.get('subject', '')
            raw_price = ad.get('price_byn')
            total_gb = get_total_gb(title)

            if total_gb and raw_price and str(raw_price).isdigit():
                price = int(raw_price) / 100
                price_per_gb = price / total_gb

                if price_per_gb >= 3.0: # "такого не бывает!!"
                    all_ram.append({
                        'title': title,
                        'price': price,
                        'gb': total_gb,
                        'price_per_gb': price_per_gb,
                        'link': ad.get('ad_link', '')
                    })

        next_token = None # сигма курсорная пагинация
        for p in data.get('pagination', {}).get('pages', []):
            if p.get('label') == 'next':
                next_token = p.get('token')
                break

        if not next_token:
            break

        params['cursor'] = next_token
        page += 1

all_ram.sort(key=lambda item: item['price_per_gb'])

print(f"Отобрано предложений ОЗУ: {len(all_ram)}\nТоп-30 по цене за 1 ГБ:")
for item in all_ram[:30]:
    print(f"{item['price_per_gb']:.2f} BYN/ГБ | {f"{item['price']:.2f} BYN ({item['gb']} ГБ)":<20} | {item['title']} -> {item['link']}")