import requests

headers = {
    'accept': '*/*',
    'accept-language': 'ru-BY,ru;q=0.9,be-BY;q=0.8,be;q=0.7,ru-RU;q=0.6,en-US;q=0.5,en;q=0.4',
    'referer': 'https://quotes.toscrape.com/scroll',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36',
    'x-requested-with': 'XMLHttpRequest',
}

has_next = True
page = 1

authors_qbt = {}

while has_next:
    params = {
    'page': page,
    }

    response = requests.get(
        'https://quotes.toscrape.com/api/quotes',
        params=params,
        headers=headers
    )

    if response.status_code == 200 and 'application/json' in response.headers.get('Content-Type', ''):
        data = response.json()
        quotes = []
        has_next = data['has_next']
        
        for quote in data.get('quotes', []):
            author = quote.get('author')
            text = quote.get('text')
            name = author['name']

            if name and text:
                quotes.append({
                    'name': name,
                    'text': text
                })

        for item in quotes:
            author_name = item['name']
            authors_qbt[author_name] = authors_qbt.get(author_name, 0) + 1

        page += 1
    else:
        print("Ошибка: ", response.status_code)
        print(response.text[:300])
        break

top_3 = sorted(authors_qbt.items(), key=lambda item: item[1], reverse=True)[:3]

print("Топ-3 самых цитируемых авторов:")
for author, count in top_3:
    print(f"{author}: {count}")
