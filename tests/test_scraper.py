import os

import requests

from ..scraper import get_book_data
from ..scraper import scrape_books
import pytest


@pytest.fixture
def book_url():
    return "http://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"


def test_get_book_data_is_not_none(book_url):
    result = get_book_data(book_url)
    assert result is not None


def test_get_book_data_has_title(book_url):
    result = get_book_data(book_url)
    t = result['title']
    assert t is not None
    assert result['title'] == 'A Light in the Attic'


def test_get_book_data_has_price(book_url):
    result = get_book_data(book_url)
    p = result['price']
    assert p is not None
    assert p == 'Â£51.77'


def test_get_book_data_has_description(book_url):
    result = get_book_data(book_url)
    assert result['description'] is not None


def test_get_book_data_has_product_info(book_url):
    result = get_book_data(book_url)
    p_info = result['product_info']
    assert p_info is not None
    assert type(p_info) is dict
    assert p_info['Product Type'] is not None
    assert p_info['Tax'] is not None


def test_get_book_data_has_error(book_url, mocker):
    m_resp = requests.Response()
    m_resp.status_code = 404
    mocker.patch('requests.get', return_value=m_resp)
    result = get_book_data(book_url)
    assert len(result) == 0


def test_scrape_books_success_no_save_result():
    result = scrape_books(n=1)
    assert result is not None
    assert len(result.keys()) == 20


def test_scrape_books_has_error(mocker):
    m_resp = requests.Response()
    m_resp.status_code = 404
    mocker.patch('requests.get', return_value=m_resp)
    result = scrape_books(n=2)
    assert result is not None
    assert len(result.keys()) == 0


def test_scrape_books_success_with_save_result():
    result = scrape_books(n=1, is_save=True, filename='data.txt')
    assert result is not None
    assert len(result.keys()) == 20
    with open('data.txt', 'r') as f:
        assert len(f.readlines()) == 20
    os.remove('data.txt')
