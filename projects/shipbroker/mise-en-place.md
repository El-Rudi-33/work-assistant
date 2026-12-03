# Mise en place — ordre et liens

Fiche à ouvrir pendant la séance avec Oscar. Liens vérifiés le 2026-12-03, sauf mention contraire.

## Avant la séance (Thomas seul)

1. **Clé API Claude** : <https://platform.claude.com> (lien non revérifié), créer une clé, mettre quelques dollars de crédit. Sert à lancer le moteur pour de vrai (SHB-015).
2. **VPS Infomaniak** : <https://www.infomaniak.com/fr/hebergement/vps-lite> (tarifs VPS Cloud : <https://www.infomaniak.com/fr/hebergement/vps-cloud/tarifs>). Linux (Debian ou Ubuntu), la plus petite taille suffit. Le VPS Lite n'a ni snapshots ni disponibilité garantie : prévoir une sauvegarde de la base.
3. **Un sous-domaine** qui pointe vers le VPS : Telnyx n'appelle qu'une adresse en HTTPS.
4. **Déployer le receiver** sur le VPS (fichiers de déploiement à écrire, voir « Reste à coder »).

## Avec Oscar, dans l'ordre

| # | Étape | Lien |
|---|---|---|
| 0 | Vérifier : WhatsApp Business ≥ 2.24.17 sur son téléphone, accord de son employeur, il connaît son identifiant Facebook | — |
| 1 | Exporter 2 ou 3 conversations WhatsApp et donner 5 exemples de son format | — |
| 2 | Créer le compte Telnyx | <https://telnyx.com/sign-up> (non revérifié), puis <https://portal.telnyx.com> |
| 3 | Brancher son numéro : cocher **Enable WhatsApp Business App coexistence** avant de lancer l'Embedded Signup. Le bouton « Add Number » ne fait pas la coexistence | <https://developers.telnyx.com/docs/messaging/whatsapp/coexistence> |
| 4 | Dans la fenêtre Meta : il se connecte à Facebook, scanne le QR code depuis son app Business, choisit de partager ou non l'historique | <https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users> |
| 5 | Attendre que le numéro passe de `sync_pending` à `active` | même page Telnyx |
| 6 | Régler l'adresse du webhook : Messaging → Messaging Profiles → Webhook URL | <https://developers.telnyx.com/docs/messaging/whatsapp/coexistence/webhooks> |
| 7 | Test : quelqu'un lui écrit, on vérifie que le message est dans la base | — |
| 8 | Il reconnecte WhatsApp Web et ses appareils liés (déconnectés à l'étape 4) | — |
| 9 | Numéro robot : acheter un numéro, l'enregistrer en WhatsApp API (flux standard cette fois) | <https://developers.telnyx.com/docs/messaging/whatsapp/embedded-signup/index> |
| 10 | Il envoie un premier message au robot (ouvre la fenêtre de 24 h) | — |
| 11 | Moyen de paiement Telnyx | portail Telnyx |

Pour débrancher : dans l'app Business, Paramètres → Compte → Plateforme Business.

## Ce qu'il faut d'Oscar

- Son téléphone avec l'app WhatsApp Business à jour, et son identifiant Facebook.
- L'accord de son employeur (messages clients stockés sur un serveur tiers).
- L'export de conversations et 5 exemples de messages réécrits à sa façon.
- Ce qu'il fait des pièces jointes et des vocaux (ignorés pour l'instant).
- Une carte pour Telnyx, ou l'accord sur qui paie.
- Un message par jour au robot.

## Reste à coder

- `TelnyxSender` (envoi par le numéro robot) : à écrire quand le compte existe.
- Fichiers de déploiement : service, HTTPS, sauvegarde.
- Ajuster `receiver.py` sur le premier vrai message reçu (forme du message déduite de la doc).
- Remplacer `rules/format.md` par le vrai format d'Oscar.
- Pièces jointes et vocaux.

## Inconnues

- Suisse éligible à la coexistence : aucune des listes de pays exclus trouvées ne la cite, mais ces listes se contredisent et Meta n'en publie pas.
- Prix Telnyx des messages entrants et d'un numéro suisse.
- Prix exact du VPS Lite (à lire sur la page de commande).
