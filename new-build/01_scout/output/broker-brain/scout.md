# Scout — broker-brain

## Idée
Un agent reçoit les messages WhatsApp professionnels d'un ship broker (chimie liquide), les range dans une base, en extrait les faits, écarte les doublons, les réécrit dans son format et les lui renvoie à lui seul.

## Builds proches
- [pa-audio-journal](../../../../builds/pa-audio-journal.md) : transcription Whisper, utile plus tard pour les notes vocales reçues.
- [lds-harnais-generation](../../../../builds/lds-harnais-generation.md) : produire un texte sans rien inventer, avec validateurs.

## Recettes applicables
- [grounded-generation](../../../../knowhow/grounded-generation.md) : chaque valeur vient du message, un champ absent reste vide.
- [icm-workspace](../../../../knowhow/icm-workspace.md) : les règles vivent dans des fichiers à part du code (`rules/`).

## À copier
| Fichier | Repo | Tel quel / adapté | Retenu |
|---|---|---|---|
| `Journal/Dev/scripts/transcribe.py` | El-Rudi-33/personal-assistant | adapté, plus tard (pièces jointes) | non, pas pour cette version |
| le principe « rien d'inventé, champ vide sinon » | recette grounded-generation | adapté | [x] |

## Manques
Tout le reste est neuf : réception d'un webhook, base, règles de doublons, appels à l'API Claude, envoi par WhatsApp.

Choix validés par Thomas le 2026-12-01 en session (« tu peux gérer la mise en place de ces parties code »).
