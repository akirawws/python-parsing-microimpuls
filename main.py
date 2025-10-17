import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE_URL = "https://micro.im/"
MAIN_URL = urljoin(BASE_URL, "docs/smarty/portal-and-apps-settings")
OUTPUT_FILE = "microimpuls_docs.txt"
VECTOR_FILE = "вектор.txt"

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
        return [], []

    result_text = []
    result_vector = []

    content_nodes = soup.find_all(["h4", "p", "pre", "img"], class_=lambda x: True)

    for node in content_nodes:
        if node.name == "h4" and "wp-block-heading" in node.get("class", []):
            keyword = node.get_text(strip=True)
            result_text.append(f"<keyword>{keyword}<keyword>\n")
            result_vector.append(f"NVY_KEYWORD:{keyword}\n")
        elif node.name == "p" and not node.get("class"):
            text = node.get_text(strip=True)
            if text:
                result_text.append(text + "\n")
                result_vector.append(f"NVY_TEXT:{text}\n")
        elif node.name == "pre" and "wp-block-preformatted" in node.get("class", []):
            code_text = node.get_text()
            if code_text:
                result_text.append("<code>\n" + code_text + "\n<code>\n\n")
                result_vector.append(f"NVY_CODE:{code_text}\n")
        elif node.name == "img":
            img_src = node.get("src")
            if img_src:
                full_src = urljoin(BASE_URL, img_src)
                result_vector.append(f"NVY_IMAGE:{full_src}\n")

    return result_text, result_vector

def main():
    links = find_links()
    sorted_links = [(title, links[title]) for title in TARGET_TITLES if title in links]

    all_vectors = []

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f_text:
        for title, url in sorted_links:
            lines_text, lines_vector = parse_page(url, title)
            if lines_text:
                f_text.writelines(lines_text)
            all_vectors.extend(lines_vector)

    with open(VECTOR_FILE, "w", encoding="utf-8") as f_vector:
        f_vector.writelines(all_vectors)

    print(f"✅ Данные успешно сохранены в {OUTPUT_FILE} и {VECTOR_FILE}")

if __name__ == "__main__":
    main()