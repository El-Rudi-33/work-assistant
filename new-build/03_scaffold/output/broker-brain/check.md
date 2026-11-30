# Check — broker-brain

`pass` pour le squelette : `python -m pytest` dans `projects/shipbroker/code/`, 13 tests passent (2026-12-01), avec un faux modèle hors ligne.

Non couvert par ce check : les appels réels à l'API Claude (pas de clé dans l'environnement), l'envoi par Telnyx (non écrit), la réception d'un vrai événement Telnyx.
