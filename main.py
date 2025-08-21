import requests
from bs4 import BeautifulSoup
import time

# Ключевые слова
KEYWORDS = ['дизайн', 'фото', 'web', 'python']

# Базовый URL
BASE_URL = "https://habr.com/ru/articles/page{}/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/119.0 Safari/537.36"
}


def get_article_text(url: str) -> str:
    """Загружает страницу статьи и возвращает полный текст"""
    resp = requests.get(url, headers=HEADERS)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    # Основной контейнер статьи
    content = soup.find("div", class_="tm-article-presenter__content")
    if content:
        return content.get_text(separator=" ").lower()
    return ""


def parse_page(page_number: int):
    """Парсит список статей на странице и ищет ключевые слова"""
    url = BASE_URL.format(page_number)
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    articles = soup.find_all("article")
    results = []

    for article in articles:
        title_tag = article.find("h2")
        if not title_tag:
            continue

        title = title_tag.text.strip()
        link = title_tag.find("a")["href"]
        if not link.startswith("http"):
            link = "https://habr.com" + link

        date_tag = article.find("time")
        date = date_tag["datetime"] if date_tag else "N/A"

        # Сначала проверим превью
        preview_text = article.get_text(separator=" ").lower()
        match = any(word.lower() in preview_text for word in KEYWORDS)

        # Если не нашли в превью — идём в саму статью
        if not match:
            full_text = get_article_text(link)
            match = any(word.lower() in full_text for word in KEYWORDS)

        if match:
            results.append(f"{date} – {title} – {link}")

        time.sleep(1)  # чтобы не перегружать сервер

    return results


def main():
    all_results = []

    for page in range(1, 3):  # например, 2 страницы
        all_results.extend(parse_page(page))

    for line in all_results:
        print(line)

    with open("results.txt", "w", encoding="utf-8") as f:
        for line in all_results:
            f.write(line + "\n")


if __name__ == "__main__":
    main()
