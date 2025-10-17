import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import numpy as np

BASE_URL = "https://micro.im/"
MAIN_URL = urljoin(BASE_URL, "docs/smarty/portal-and-apps-settings")
OUTPUT_FILE = "microimpuls_docs.txt"
VECTOR_FILE = "vector.npy"

TARGET_TITLES = [
    "Опции портала",
    "Опции интерфейса focus",
    "Опции интерфейса impuls",
    "Опции интерфейса futuristic",
    "Опции интерфейса infinitly",
    "Опции интерфейса sibseti",
    "Опции интерфейса redmax",
    "Как поменять шаблон оформления",
    "Как включить интерфейс Futuristic X",
    "Дашборд в Futuristic",
    "Диплинки",
    "Опции мобильного приложения",
    "Режим Stand-By",
    "Пин-коды"
]

def fetch_html(url):
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        return BeautifulSoup(r.text, "html.parser")
    except requests.exceptions.RequestException as e:
        print(f"⚠️ Не удалось получить {url}: {e}")
        return None

def find_links():
    soup = fetch_html(MAIN_URL)
    if not soup:
        return {}
    links = {}
    for a in soup.find_all("a"):
        text = a.get_text(strip=True)
        if text in TARGET_TITLES:
            href = a.get("href")
            if href:
                href = urljoin(BASE_URL, href)
                links[text] = href
    return links

def parse_page(url, title):
    soup = fetch_html(url)
    if not soup:
        print(f"⚠️ Пропущена страница: {title} ({url})")
        return []

    blocks = []

    headings = soup.find_all("h4", class_=lambda x: x and "wp-block-heading" in x)
    for heading in headings:
        current_block = [f"<keyword>{heading.get_text(strip=True)}<keyword>"]

        for sibling in heading.find_next_siblings():
            if sibling.name == "h4" and "wp-block-heading" in sibling.get("class", []):
                break

            text = sibling.get_text(strip=True)
            if text:
                if sibling.name == "pre":
                    current_block.append(f"<code>\n{text}\n<code>")
                else:
                    current_block.append(text)

            imgs = sibling.find_all("img")
            for img in imgs:
                img_src = img.get("src") or img.get("data-src")
                if img_src:
                    full_src = urljoin(BASE_URL, img_src)
                    current_block.append(full_src)

        blocks.append(current_block)

    return blocks

def main():
    links = find_links()
    sorted_links = [(title, links[title]) for title in TARGET_TITLES if title in links]

    all_blocks = []

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f_text:
        for title, url in sorted_links:
            blocks = parse_page(url, title)
            for block in blocks:
                f_text.writelines([elem + "\n" for elem in block])
            all_blocks.extend(blocks)

    np.save(VECTOR_FILE, np.array(all_blocks, dtype=object))
    print(f"✅ Данные успешно сохранены в {OUTPUT_FILE} и {VECTOR_FILE}")

if __name__ == "__main__":
    main()