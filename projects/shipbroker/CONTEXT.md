---
title: Broker Brain
description: Un cerveau et un tableau de bord pour un ship broker — les e-mails, WhatsApp et notes vocales deviennent des lignes, les lignes deviennent des matchs navire ↔ cargo
status: exploring
prefix: SHB
repo: —
updated: 2026-12-01
---
# Broker Brain

`status` : exploring | building | paused | done.

## But
Un ship broker voit chaque matin les navires bientôt libres, les cargos en recherche et les matchs à appeler, à partir de ses propres messages et de ce qu'il a entendu au téléphone, avant que l'info n'arrive sur une position list.

## Ce qu'on a appris au premier appel (2026-11-30)
- Segment : chimie liquide (par exemple l'éthanol), pas le vrac sec de la démo.
- Les demandes de cargo lui arrivent d'un négociant qui lui confie la recherche du navire : peu de course contre d'autres brokers. Le gain est administratif (recopier, reformater, faire suivre), pas la vitesse.
- Première étape voulue : un agent branché sur son WhatsApp professionnel qui classe les messages dans une base, les réécrit dans son format, écarte les doublons et se les envoie à lui-même. Lui relit et transfère à qui il veut.
- Beaucoup d'entreprises tentent de construire ce genre de système ; son équipe R&D peut-être aussi.
- Suites proposées par lui : une mise en relation avec un ami opérateur, et une discussion avec sa R&D.

## Jalons
- [x] Premier appel
- [ ] Étape 0 : le moteur (classer, extraire, dédoublonner, réécrire) jugé par lui sur ses vrais messages, hors WhatsApp
- [ ] Étape 1 : branchement à WhatsApp en direct, l'agent n'écrit qu'à lui
- [ ] Étape 2 : tableau de bord et matchs ; plus tard, prédiction des routes

## Prochaines actions
Les 3 premières tâches ouvertes de `tasks.md`, par ID : SHB-003, SHB-015, SHB-009.

## Blocages
- aucun

## Pistes
- Les plateformes du marché tirent leur valeur des e-mails lus automatiquement, pas de l'AIS : l'angle est l'info privée du broker ([rapport-ais.md](rapport-ais.md)).
- Pas d'enregistrement des appels : une note vocale de 30 secondes dictée après l'appel (brique existante : build `pa-audio-journal`).
- Cible proche du projet Como Marketing (négoce et shipping) : un pilote réussi peut servir de preuve.

## Pièces
- [code/](code/README.md) : le code (emplacement provisoire), fiche build [broker-brain](../../builds/broker-brain.md)
- [demo/workflow.html](demo/workflow.html) : l'animation du trajet d'un message et de ce qu'il faut avoir (page publiée : https://claude.ai/artifact/SuSnhC8arzrM1LGYd61kzx)
- [plan.md](plan.md) : le plan de mise en place, phase par phase
- [fiche-appel.md](fiche-appel.md) : questions du premier appel, et comment définir « ça marche »
- [rapport-ais.md](rapport-ais.md) : l'AIS, les logiciels du secteur, un MVP réaliste
- [demo/index.html](demo/index.html) : l'animation en deux scènes (page publiée : https://claude.ai/artifact/Sz91mt9QTUaaqMXT3Aroyn) ; `demo/record.js` la réenregistre en vidéo
