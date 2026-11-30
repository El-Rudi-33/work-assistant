---
title: Broker Brain
description: Reçoit les messages WhatsApp d'un ship broker, en extrait les faits, écarte les doublons, les réécrit dans son format et les met en file d'envoi
status: prototype
project: SHB
repo: El-Rudi-33/work-assistant
path: projects/shipbroker/code/
stack: [python, sqlite, claude-api, telnyx, whatsapp]
knowhow: [grounded-generation]
updated: 2026-12-01
---
# Broker Brain

`status` : prototype | prod | abandonné.

## Ce qu'elle fait
Message WhatsApp (webhook Telnyx ou export) → enregistrement brut en SQLite → extraction des faits par Claude → comparaison aux faits connus (nouveau, mise à jour, doublon, doublon possible) → réécriture dans le format du broker → boîte d'envoi. Emplacement provisoire : le code ira dans le repo build privé.

## Comment la lancer
`python -m brokerbrain` depuis `projects/shipbroker/code/` (commandes `import`, `process`, `outbox`, `report`, `serve`). Secrets : `ANTHROPIC_API_KEY`, `TELNYX_PUBLIC_KEY`. Tests hors ligne : `python -m pytest`.

## Réutilisable
- [`brokerbrain/receiver.py`](https://github.com/El-Rudi-33/work-assistant/blob/main/projects/shipbroker/code/brokerbrain/receiver.py) : webhook signé Ed25519 qui enregistre puis répond, tolérant aux doubles livraisons
- [`brokerbrain/export_import.py`](https://github.com/El-Rudi-33/work-assistant/blob/main/projects/shipbroker/code/brokerbrain/export_import.py) : lecture d'un export de conversation WhatsApp (iOS et Android)
- [`brokerbrain/llm.py`](https://github.com/El-Rudi-33/work-assistant/blob/main/projects/shipbroker/code/brokerbrain/llm.py) : extraction en sortie structurée et réécriture, prompts dans des fichiers à part

## Leçons techniques
- Un doublon se juge sur les faits extraits, par du code déterministe, pas par le modèle : ce qui est caché au broker doit pouvoir s'expliquer.
- Deux fenêtres de dates qui se chevauchent ne sont pas « les mêmes » : un changement de laycan était écarté comme doublon jusqu'à ce qu'un test le montre.

## Limites
Jamais lancé contre l'API Claude réelle ni contre Telnyx. L'envoi n'est pas écrit. Le format du broker est un exemple inventé.
