# Brief — broker-brain

- **But** : le broker reçoit, dans une conversation WhatsApp avec un numéro robot, chaque information utile réécrite dans son format, sans doublon, prête à transférer.
- **Entrées** : messages WhatsApp de son numéro professionnel (coexistence, via Telnyx) ; en attendant, un export de conversation.
- **Sorties** : messages réécrits (nouveau, mise à jour, doublon possible) ; une base de tous les messages et des faits ; un récapitulatif quotidien des doublons écartés.
- **Déclencheur** : chaque message entrant (webhook).
- **Stack** : Python, SQLite, API Claude (extraction : Claude Opus 5.5 ; réécriture : Claude Sonnet 5.5, choix de Thomas), Telnyx, un petit serveur.
- **Réutilise** : le principe de la recette [grounded-generation](../../../../knowhow/grounded-generation.md).
- **Critère de réussite** : sur 30 de ses vrais messages, la grande majorité des réécritures transférable sans retouche, aucun message écarté à tort.
- **Hors périmètre** : pièces jointes, groupes, tableau de bord, matchs navire ↔ cargo, prédiction des routes.
- **Repo d'accueil** : provisoirement `projects/shipbroker/code/` dans work-assistant (choix de Thomas, « je le déplacerai ») ; cible : le repo build privé de l'agence (COM-004, SHB-014). Ce repo-ci est public : aucun message réel ni clé n'y entre.

Plan détaillé : [plan.md](../../../../projects/shipbroker/plan.md).
