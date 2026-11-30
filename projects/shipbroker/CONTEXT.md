---
title: Broker Brain
description: Un cerveau et un tableau de bord pour un ship broker — les e-mails, WhatsApp et notes vocales deviennent des lignes, les lignes deviennent des matchs navire ↔ cargo
status: exploring
prefix: SHB
repo: —
updated: 2026-11-30
---
# Broker Brain

`status` : exploring | building | paused | done.

## But
Un ship broker voit chaque matin les navires bientôt libres, les cargos en recherche et les matchs à appeler, à partir de ses propres messages et de ce qu'il a entendu au téléphone, avant que l'info n'arrive sur une position list.

## Jalons
- [ ] Premier appel : segment, volume de messages, une affaire gagnée racontée, une métrique et une baseline
- [ ] Pilote sur une vingtaine de navires, 4 à 6 semaines
- [ ] V2 : prédiction des routes (AIS + historique + ouï-dire)

## Prochaines actions
Les 3 premières tâches ouvertes de `tasks.md`, par ID : SHB-001, SHB-002, SHB-003.

## Blocages
- aucun

## Pistes
- Les plateformes du marché tirent leur valeur des e-mails lus automatiquement, pas de l'AIS : l'angle est l'info privée du broker ([rapport-ais.md](rapport-ais.md)).
- Pas d'enregistrement des appels : une note vocale de 30 secondes dictée après l'appel (brique existante : build `pa-audio-journal`).
- Cible proche du projet Como Marketing (négoce et shipping) : un pilote réussi peut servir de preuve.

## Pièces
- [fiche-appel.md](fiche-appel.md) : questions du premier appel, et comment définir « ça marche »
- [rapport-ais.md](rapport-ais.md) : l'AIS, les logiciels du secteur, un MVP réaliste
- [demo/index.html](demo/index.html) : l'animation en deux scènes (page publiée : https://claude.ai/artifact/Sz91mt9QTUaaqMXT3Aroyn) ; `demo/record.js` la réenregistre en vidéo
