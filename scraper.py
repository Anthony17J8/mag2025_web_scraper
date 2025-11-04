import time
import requests
import schedule
from bs4 import BeautifulSoup


def get_book_data(book_url: str) -> dict:
    """
    Получает данные о книге с одной страницы

    :param book_url: ссылка на книгу переданная в виде строки
    :return возвращает словарь с информацией по книге
    """

    # НАЧАЛО ВАШЕГО РЕШЕНИЯ
    print(f"Scraping book from url: {book_url}")
    book_dict = {}
    book_html = requests.get(book_url)
    if (book_html.status_code != 200):
        print("Request has error")
        return {}

    book_raw = book_html.text
    soup = BeautifulSoup(book_raw, 'html.parser')

    populate_book_dict(book_dict, "title", lambda: soup.find("h1").get_text())
    populate_book_dict(book_dict, "price", lambda: soup.find("p", attrs={"class": "price_color"}).get_text())
    populate_book_dict(book_dict, "in_stock",
                       lambda: soup.find("p", attrs={"class": "instock availability"}).get_text().strip())
    populate_book_dict(book_dict, "rating", lambda: get_rating(soup))
    populate_book_dict(book_dict, "description", lambda: get_description(soup))
    populate_book_dict(book_dict, "product_info", lambda: get_product_info(soup))

    return book_dict


def get_description(soup: BeautifulSoup) -> str:
    div_desc = soup.find("div", attrs={"id": "product_description"})
    if div_desc:
        return div_desc.find_next("p").get_text().strip()
    else:
        return ""


def populate_book_dict(book_dict: dict[str, str], key: str, book_info_sup) -> None:
    """
    Заполняет словарь информацией по книге, сохраняемой с переданным ключом

    :param book_dict: заполняемый словарь с информацией о книге
    :param key: ключ для сохранения информации по книге
    :param book_info_sup: функция, вызов которой извлекает информацию по книге
    :return: словарь с информацией по книге
    """
    info = book_info_sup()
    if info:
        book_dict[key] = info


def get_rating(soup: BeautifulSoup) -> int:
    """
    Получает информаци о рейтинге книги

    :param soup: библиотечный объект типа BeautifulSoup для парсинга html
    :return: значение рейтинга книги
    """
    rating = soup.find("p", attrs={"class": "star-rating"})
    if len(rating.get_attribute_list("class")) == 2:
        r = rating.get_attribute_list("class")[1]
        if r == 'Zero':
            return 0
        elif r == 'One':
            return 1
        elif r == 'Two':
            return 2
        elif r == 'Three':
            return 3
        elif r == 'Four':
            return 4
        elif r == 'Five':
            return 5


def get_product_info(soup: BeautifulSoup) -> dict:
    """
    Получает доп. информацию о книге (под заголовком Product Information)

    :param soup: библиотечный объект типа BeautifulSoup для парсинга html
    :return: возвращает словарь с дополнительной информацией
    """
    p_info = {}
    table_rows = soup.find("table", attrs={"class": "table table-striped"}).find_all('tr')
    for tr in table_rows:
        th = tr.find("th").get_text()
        td = tr.find("td").get_text()
        p_info[th] = td
    return p_info


def scrape_books(n=1, is_save=False, filename='artifacts/books_data.txt'):
    """
    Выполняет сбор данных по всем книгам каталога

    :param n:
    :param is_save:
    :param cat_url: ссылка на страницу каталога с книгами
    :return: возвращаем словарь с данными по каждой книге из n страниц каталога
    """

    print("Scraping books...")
    book_url = "http://books.toscrape.com/catalogue/"
    result = {}
    # итерируемся по каждой страницам каталога
    for page_num in range(1, n + 1):
        cat_url = "http://books.toscrape.com/catalogue/page-{N}.html".replace("{N}", str(page_num))
        page_resp = requests.get(cat_url)
        if page_resp.status_code != 200:
            print(f"Request to {cat_url} has error with status code {page_resp.status_code}. Scraping will be skipped")
            continue

        soup = BeautifulSoup(page_resp.text, 'html.parser')
        # находим все элементы с книгами
        articles = soup.find_all("article", attrs={"class": "product_pod"})
        for article in articles:
            # из каждого элемента извлекаем ссылку на страницу книги
            b_href = article.find_next("a").get("href", "")
            if b_href:
                result[b_href] = get_book_data(book_url + b_href)

    # сохраняем при необходимости в файл полученную информацию
    if is_save and filename:
        with open(filename, 'w', encoding='utf-8') as f:
            for k, v in result.items():
                f.write(f"{k.replace("/index.html", "")}: {v}\n")
    print("Scraping books done!")
    return result


if __name__ == "__main__":
    print("Scraper is activated")
    schedule.every().day.at("19:00").do(scrape_books, n=50, is_save=True)

    while True:
        schedule.run_pending()
        time.sleep(59)
