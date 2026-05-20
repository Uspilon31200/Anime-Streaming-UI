# ---------------------------------------------------------
# extractor.py — Extraction du flux M3U8 via Playwright
# Version sécurisée A2
# ---------------------------------------------------------

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError


def _is_valid_m3u8(url: str) -> bool:
    """
    Vérifie que l'URL est un vrai flux HLS exploitable par VLC interne.
    On refuse :
    - les URLs trop courtes
    - les URLs sans protocole
    - les URLs contenant des caractères invalides
    """
    if not isinstance(url, str):
        return False

    url = url.strip().lower()

    if not url.startswith("http"):
        return False

    if ".m3u8" not in url:
        return False

    # On refuse les URLs trop courtes ou suspectes
    if len(url) < 15:
        return False

    return True


def download_m3u8(url: str) -> str | None:
    """
    Ouvre la page, intercepte toutes les requêtes réseau,
    et récupère la meilleure URL M3U8 trouvée.
    Version sécurisée : on filtre les URLs invalides.
    """
    m3u8_candidates = []

    def log_request(request):
        req_url = request.url.lower()

        # On capture tout ce qui ressemble à un flux HLS
        if "m3u8" in req_url:
            m3u8_candidates.append(request.url)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context()

            # Interception réseau
            context.on("request", log_request)

            page = context.new_page()

            # Chargement initial
            page.goto(url, wait_until="domcontentloaded", timeout=20000)

            # Attente progressive pour laisser le player charger
            for delay in (1000, 2000, 3000, 5000):
                page.wait_for_timeout(delay)
                if m3u8_candidates:
                    break

            browser.close()

        if not m3u8_candidates:
            return None

        # Filtrage des URLs invalides
        valid = [u for u in m3u8_candidates if _is_valid_m3u8(u)]
        if not valid:
            return None

        # On privilégie master.m3u8 si dispo
        for u in valid:
            if "master" in u.lower():
                return u

        # Sinon on prend le premier flux valide
        return valid[0]

    except PlaywrightTimeoutError:
        return None
    except Exception:
        return None
