🎯 Description

Anime‑Streaming‑UI est une interface web complète permettant de regarder des animés en streaming en s’appuyant sur du web scraping dynamique.
Le projet inclut un lecteur vidéo intégré, une recherche avancée, un défilement infini, plusieurs thèmes visuels, et une gestion intelligente du cache pour accélérer les recherches et réduire les requêtes vers la source.

L’objectif était de créer une expérience fluide, moderne et performante, tout en contournant les limitations classiques du scraping (chargement dynamique, anti‑bot, pagination infinie…).
⭐ Fonctionnalités principales

    ▶️ Lecteur vidéo intégré (lecture, pause, reprise, historique)

    🔍 Recherche avancée avec suggestions et défilement infini

    🎨 Thèmes visuels (clair, sombre, colorés)

    ⏯️ Reprise automatique de lecture

    🏠 Accueil dynamique : animés récemment vus, recommandations locales

    🖼️ Affiches, synopsis et notes via scraping de métadonnées

    ⚡ Gestion du cache :

        Mise en cache locale des résultats de recherche

        Réutilisation instantanée des recherches déjà effectuées

        Réduction drastique des appels Playwright

        Amélioration notable des performances et du confort utilisateur

🛠️ Stack technique

    Python — backend scraping et API

    Playwright — extraction dynamique des pages VoirAnime

    FastAPI / Flask — API REST servant les données au front

    JavaScript — logique front-end

    HTML / CSS — interface utilisateur

    LocalStorage / Cache interne — stockage des recherches et préférences

    FFmpeg (si utilisé) — traitement ou proxy vidéo

    SQLite / JSON — persistance minimale (historique, favoris, cache)

🚀 Points techniques intéressants

    Contournement du chargement dynamique via Playwright headless

    Implémentation d’un cache local intelligent pour accélérer les recherches

    Défilement infini avec récupération progressive des résultats

    Player intégré avec reprise automatique

    Architecture séparée front / API / scraping

    Optimisation du scraping pour réduire les temps de réponse

📦 Installation

    Installer les dépendances Python

    Installer Playwright + navigateurs

    Lancer l’API backend

    Ouvrir l’interface web

    Profiter du streaming

