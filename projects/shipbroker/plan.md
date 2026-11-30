# Plan de mise en place — Broker Brain, étape WhatsApp

Écrit le 2026-12-01. But : un agent qui reçoit les messages WhatsApp professionnels d'Oscar, les range, les réécrit dans son format, écarte les doublons et les lui renvoie à lui seul.

Ce plan repose sur la documentation de Meta et de Telnyx, pas encore sur un essai réel. Les phases 0 et 1 servent à remplacer ces hypothèses par des mesures.

## Le système visé

```
négociant ──WhatsApp──▶ numéro d'Oscar (app WhatsApp Business, inchangée pour lui)
                              │ coexistence : Meta copie chaque message
                              ▼
                        prestataire agréé (Telnyx)
                              │ webhook
                              ▼
   réception ──▶ journal brut ──▶ file ──▶ agent : classer · extraire · dédoublonner · réécrire
                                                    │
                                                    ▼
                                    envoi à Oscar seul (second numéro ou Telegram)
```

- Réception : vérifie la signature, répond en moins de 2 secondes, enregistre le message brut, ignore les doubles livraisons.
- Journal brut : rien n'est traité avant d'être enregistré ; on peut rejouer.
- Agent : travaille après coup, à part. N'écrit qu'à Oscar, jamais à un tiers.
- Surveillance : compte quotidien reçus / traités / écartés, alerte si rien n'arrive pendant les heures de travail.

## Phases

| Phase | Quoi | Qui | Condition pour passer à la suite |
|---|---|---|---|
| 0 · Moteur hors WhatsApp | Sur un export de ses conversations et 5 à 10 exemples de son format : classer, extraire, dédoublonner, réécrire | Oscar fournit, Claude construit | Oscar juge 30 messages réécrits : la grande majorité transférable sans retouche, aucun message écarté à tort |
| 1 · Essai du branchement | Coexistence directement sur le numéro d'Oscar (décision du 2026-12-01), en lecture seule, via Telnyx ; programme de réception sur un petit serveur ; comptage envoyés / reçus sur plusieurs jours, texte et pièces jointes | Thomas ouvre les comptes, Claude écrit le programme | Tous les messages envoyés sont reçus ; délai mesuré ; prix connu ; branchement « actif » stable |
| 2 · Canal de retour | Choisir comment les messages réécrits lui reviennent : second numéro par l'API, ou Telegram ; l'essayer sur le numéro de test | Thomas et Oscar choisissent | Oscar peut transférer un message réécrit en deux gestes |
| 3 · Accords | Oscar accepte ce que la coexistence désactive (appels WhatsApp, étiquettes, réponses rapides) ; son employeur accepte le passage des messages par un service externe ; règles de conservation et d'effacement écrites | Oscar, Thomas | Accord écrit, même court |
| 4 · Pilote sur son numéro | 2 semaines en observation : tout message réécrit lui est envoyé, récapitulatif quotidien des doublons écartés | Tous | Les mesures ci-dessous tiennent, et il s'en sert sans qu'on le relance |
| 5 · Suite | Tableau de bord, puis matchs navire ↔ cargo sur la base remplie | — | — |

Les phases 0 et 1 avancent en parallèle : l'une ne dépend que d'Oscar, l'autre que de Thomas.

## Règles de conception

- Un doublon se juge sur les faits extraits (navire, produit, quantité, ports, dates), jamais sur le texte ni sur le seul identifiant du message.
- Dans le doute, on envoie avec la mention « doublon possible ». Un message écarté à tort coûte plus cher qu'un doublon.
- Même fait, autre source : on n'envoie pas, on note « aussi reçu de ».
- Même navire ou cargo, détail changé : c'est une mise à jour, envoyée comme telle.
- Aucune valeur inventée : un champ absent du message reste vide.

## Mesures du pilote

- Part des messages réécrits transférés sans retouche.
- Messages écartés à tort : zéro visé.
- Messages envoyés à son numéro et jamais reçus par le système : zéro visé.
- Temps gagné par jour, à son estimation.

## Ce qu'on ne sait pas encore

- Le prix chez Telnyx, et le prix des messages reçus.
- Comment récupérer les pièces jointes WhatsApp chez Telnyx (non documenté).
- Si l'API peut écrire dans sa conversation avec lui-même (probablement non).
- Si la coexistence est ouverte aux numéros suisses (aucune restriction trouvée, aucune confirmation non plus).
- Ce que construit déjà sa R&D.

## Risques

| Risque | Parade |
|---|---|
| Branchement capricieux, messages non livrés (retours de terrain chez d'autres outils) | Phase 1 sur numéro de test, comptage sur plusieurs jours avant de toucher au sien |
| Livraison « au mieux », sans garantie | Comptage quotidien, alerte de silence ; il garde son app, rien n'est perdu pour lui |
| Double livraison dont la première copie est vide | Ne jamais écarter sur l'identifiant seul |
| Son employeur refuse | Phase 3 avant tout branchement sur son numéro |
| Sa R&D livre la même chose | SHB-007 au plus tôt |

## Voie de repli

Si la coexistence échoue en phase 1 : il transfère à la main ses messages à un numéro robot officiel. Plus de gestes pour lui, aucun risque. L'appareil lié non officiel reste écarté pour son numéro professionnel (risque de bannissement).

## Où vit le code

Dans un repo privé à créer par le pipeline `new-build`, pas dans ce hub.
