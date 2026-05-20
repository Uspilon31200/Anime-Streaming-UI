# ---------------------------------------------------------
# scraper.py — Recherche VoirAnime optimisée + lazy loading
# ---------------------------------------------------------

import requests
import json
import os
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urljoin
from .settings import BASE_URL, HEADERS, REQUEST_TIMEOUT

CACHE_FILE = "search_cache.json"


# ---------------------------------------------------------
# CACHE
# ---------------------------------------------------------

def load_cache():
    if not os.path.exists(CACHE_FILE):
        return {}
    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}


def save_cache(cache):
    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(cache, f, indent=2, ensure_ascii=False)
    except:
        pass


def _query_key(query: str, only_vf: bool) -> str:
    return f"{query.lower()}|vf={only_vf}"


# ---------------------------------------------------------
# HTTP SAFE REQUEST
# ---------------------------------------------------------

def _safe_request(url: str, retries=2):
    for _ in range(retries):
        try:
            r = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
            if r.status_code == 200:
                return r.text
        except requests.exceptions.RequestException:
            continue
    return None


# ---------------------------------------------------------
# FETCH SEARCH PAGE
# ---------------------------------------------------------

def _fetch_page(page: int, query: str, only_vf: bool):
    """
    Récupère une page de résultats VoirAnime.
    Retourne une liste de dicts {title, url}.
    """
    url = f"{BASE_URL}/page/{page}/?post_type=wp-manga&s={query}"
    html = _safe_request(url)

    if not html:
        return []

    soup = BeautifulSoup(html, "html.parser")

    items = (
        soup.select("div.c-tabs-item__content")
        or soup.select("div.row.c-tabs-item__content")
        or soup.select("div.tab-content-wrap")
    )

    if not items:
        return []

    results = []

    for item in items:
        title_tag = item.find("div", class_="post-title")
        link_tag = item.find("a")

        if not title_tag or not link_tag:
            continue

        title = title_tag.get_text(strip=True)

        if only_vf and "(VF)" not in title.upper():
            continue

        url = urljoin(BASE_URL, link_tag.get("href", "").strip())

        results.append({"title": title, "url": url})

    return results


# ---------------------------------------------------------
# GET MANGA INFO (synopsis, note, image)
# ---------------------------------------------------------

def get_manga_info(url: str):
    html = _safe_request(url)
    if not html:
        return {}

    soup = BeautifulSoup(html, "html.parser")

    # Synopsis
    synopsis_tag = soup.select_one("div.summary__content")
    synopsis = synopsis_tag.get_text(strip=True) if synopsis_tag else ""

    # Note
    rating_tag = soup.select_one("span.total_votes")
    note = rating_tag.get_text(strip=True) if rating_tag else ""

    # Image
    img_tag = soup.select_one("div.summary_image img")
    image_url = urljoin(BASE_URL, img_tag["src"]) if img_tag else ""

    return {
        "synopsis": synopsis,
        "note": note,
        "image": image_url
    }


# ---------------------------------------------------------
# GET EPISODES
# ---------------------------------------------------------

def get_episodes(manga_url: str):
    """
    Récupère la liste des épisodes d’un manga.
    Retourne une liste de dicts {title, url}.
    """
    html = _safe_request(manga_url)
    if not html:
        return []

    soup = BeautifulSoup(html, "html.parser")

    episodes = []

    for li in soup.select("li.wp-manga-chapter > a"):
        title = li.get_text(strip=True)
        url = urljoin(BASE_URL, li.get("href", "").strip())
        episodes.append({"title": title, "url": url})

    episodes.reverse()
    return episodes


# ---------------------------------------------------------
# FILM DETECTION
# ---------------------------------------------------------

def is_film(episodes: list) -> bool:
    return len(episodes) == 1


# ---------------------------------------------------------
# ENRICHISSEMENT
# ---------------------------------------------------------

def _enrich_item(item: dict) -> dict:
    info = get_manga_info(item["url"])
    item.update(info)

    eps = get_episodes(item["url"])
    item["is_film"] = len(eps) == 1

    return item


def _enrich_batch(items):
    enriched = []
    with ThreadPoolExecutor(max_workers=10) as exe:
        futures = {exe.submit(_enrich_item, item): item for item in items}
        for f in as_completed(futures):
            try:
                enriched.append(f.result())
            except Exception:
                continue
    return enriched


# ---------------------------------------------------------
# ITERATEUR BRUT (toutes les pages, sans limite)
# ---------------------------------------------------------

def _iter_raw_results(query: str, only_vf: bool):
    page = 1
    while True:
        page_results = _fetch_page(page, query, only_vf)
        if not page_results:
            break
        for item in page_results:
            yield item
        page += 1


# ---------------------------------------------------------
# SEARCH LAZY — générateur pour scroll infini
# ---------------------------------------------------------

def search_manga_lazy(query: str, only_vf=False, batch_size=12):
    """
    Générateur de résultats enrichis, renvoyés par petits batches.
    - pas de max_pages : on parcourt toutes les pages jusqu’à épuisement
    - le scraping s’arrête si l’appelant arrête d’itérer
    """
    query_key = _query_key(query, only_vf)
    cache = load_cache()

    # 1. Si déjà en cache → on renvoie directement
    if query_key in cache:
        for item in cache[query_key]:
            yield item
        return

    collected = []
    batch = []

    for raw_item in _iter_raw_results(query, only_vf):
        batch.append(raw_item)
        if len(batch) >= batch_size:
            enriched_batch = _enrich_batch(batch)
            for enriched in enriched_batch:
                collected.append(enriched)
                yield enriched
            batch = []

    if batch:
        enriched_batch = _enrich_batch(batch)
        for enriched in enriched_batch:
            collected.append(enriched)
            yield enriched

    cache[query_key] = collected
    save_cache(cache)


# ---------------------------------------------------------
# SEARCH COMPAT — garde l’ancienne API
# ---------------------------------------------------------

def search_manga(query: str, only_vf=False, max_pages=10):
    """
    Version compatible :
    - même signature
    - retourne une liste complète
    - utilise le moteur lazy en interne
    """
    return list(search_manga_lazy(query, only_vf=only_vf))


#2x CLTR+Z pour revenir à la version précédente (sans lazy loading) si besoin.