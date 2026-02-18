import requests
from bs4 import BeautifulSoup
from datetime import datetime
from functools import wraps

KEYWORDS = ['дизайн', 'фото', 'web', 'python']


# ================== ЛОГГЕР ==================

def logger(path):

    def __logger(old_function):

        @wraps(old_function)
        def new_function(*args, **kwargs):

            start_time = datetime.now()

            # -------- УМНОЕ отображение аргументов --------
            formatted_args = []

            for arg in args:
                if isinstance(arg, str) and len(arg) > 200:
                    formatted_args.append(f"<string length={len(arg)}>")
                elif hasattr(arg, 'name'):  # BeautifulSoup Tag
                    formatted_args.append(f"<Tag {arg.name}>")
                else:
                    formatted_args.append(repr(arg))

            formatted_kwargs = {}

            for k, v in kwargs.items():
                if isinstance(v, str) and len(v) > 200:
                    formatted_kwargs[k] = f"<string length={len(v)}>"
                else:
                    formatted_kwargs[k] = repr(v)

            try:
                result = old_function(*args, **kwargs)

                # -------- УМНОЕ отображение результата --------
                if isinstance(result, str) and len(result) > 200:
                    result_repr = f"<string length={len(result)}>"
                elif isinstance(result, list):
                    result_repr = f"<list length={len(result)}>"
                elif hasattr(result, 'name'):
                    result_repr = f"<Tag {result.name}>"
                else:
                    result_repr = repr(result)

                log_line = (
                    f"{start_time} | "
                    f"{old_function.__name__} | "
                    f"args={formatted_args} | "
                    f"kwargs={formatted_kwargs} | "
                    f"result={result_repr}\n"
                )

            except Exception as e:
                log_line = (
                    f"{start_time} | "
                    f"{old_function.__name__} | "
                    f"ERROR={repr(e)}\n"
                )
                raise

            finally:
                with open(path, 'a', encoding='utf-8') as f:
                    f.write(log_line)

            return result

        return new_function

    return __logger


# ================== СКРАППЕР ==================

@logger('scraper.log')
def get_page(url):
    response = requests.get(url)
    response.raise_for_status()
    return response.text


@logger('scraper.log')
def parse_articles(html):
    soup = BeautifulSoup(html, 'html.parser')
    return soup.find_all('article')


@logger('scraper.log')
def check_article(article):

    title_block = article.find('h2')
    if not title_block:
        return None

    link_tag = title_block.find('a')
    if not link_tag:
        return None

    title = link_tag.text.strip()
    link = 'https://habr.com' + link_tag['href']

    time_tag = article.find('time')
    date = time_tag.text.strip() if time_tag else 'дата не найдена'

    preview_blocks = article.find_all('p')
    preview_text = ' '.join(p.text for p in preview_blocks)

    article_html = get_page(link)
    article_soup = BeautifulSoup(article_html, 'html.parser')

    content = article_soup.find('article')
    full_text = content.text if content else ''

    search_text = (preview_text + full_text).lower()

    if any(keyword in search_text for keyword in KEYWORDS):
        return f'{date} – {title} – {link}'

    return None


# ================== ЗАПУСК ==================

def main():
    url = 'https://habr.com/ru/articles/'
    html = get_page(url)
    articles = parse_articles(html)

    for article in articles:
        result = check_article(article)
        if result:
            print(result)


if __name__ == '__main__':
    main()