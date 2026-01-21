import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

def download_file(url, folder):
    if not os.path.exists(folder):
        os.makedirs(folder)
    
    # Очищаем URL от параметров для получения имени файла
    clean_url = url.split('?')[0]
    filename = os.path.basename(urlparse(clean_url).path)
    
    if not filename:
        return None
        
    filepath = os.path.join(folder, filename)
    
    try:
        print(f"Скачивание: {url} -> {filepath}")
        response = requests.get(url, stream=True, timeout=10)
        if response.status_code == 200:
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(1024):
                    f.write(chunk)
            return os.path.join(folder, filename)
    except Exception as e:
        print(f"Ошибка при скачивании {url}: {e}")
    return None

def process_assets(html_file, base_url="https://www.fuq.com"):
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()

    soup = BeautifulSoup(html_content, 'html.parser')
    
    # 1. Обработка изображений
    print("\n--- Обработка изображений ---")
    for img in soup.find_all('img'):
        src = img.get('src') or img.get('data-src')
        if src:
            full_url = urljoin(base_url, src)
            local_path = download_file(full_url, 'images')
            if local_path:
                if img.get('src'): img['src'] = local_path
                if img.get('data-src'): img['data-src'] = local_path

    # 2. Обработка CSS
    print("\n--- Обработка CSS ---")
    for link in soup.find_all('link', rel='stylesheet'):
        href = link.get('href')
        if href:
            full_url = urljoin(base_url, href)
            local_path = download_file(full_url, 'css')
            if local_path:
                link['href'] = local_path

    # 3. Обработка JavaScript
    print("\n--- Обработка JavaScript ---")
    for script in soup.find_all('script', src=True):
        src = script.get('src')
        if src:
            full_url = urljoin(base_url, src)
            local_path = download_file(full_url, 'js')
            if local_path:
                script['src'] = local_path

    # Сохраняем обновленный HTML
    output_file = 'index_local.html'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(str(soup))
        
    print(f"\nГотово! Обновленный файл: {output_file}")

if __name__ == "__main__":
    process_assets('index.html')
