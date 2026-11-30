# Scaffold — broker-brain

Rien n'a été copié d'un autre repo : le squelette est neuf, dans `projects/shipbroker/code/`.

| Fichier | Rôle |
|---|---|
| `brokerbrain/db.py` | base SQLite : messages bruts, faits, sources, boîte d'envoi, doublons écartés |
| `brokerbrain/receiver.py` | webhook Telnyx : signature, enregistrement, réponse immédiate |
| `brokerbrain/export_import.py` | import d'un export WhatsApp |
| `brokerbrain/llm.py` + `rules/*.md` | les deux appels à Claude et leurs prompts |
| `brokerbrain/dedupe.py` | règles de doublons, déterministes |
| `brokerbrain/pipeline.py` | traitement, file, rapport quotidien |
| `brokerbrain/sender.py` | fenêtre de 24 h ; l'envoi Telnyx reste à écrire |

Adapté de la recette grounded-generation : le prompt d'extraction interdit toute valeur non écrite dans le message.
