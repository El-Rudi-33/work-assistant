# Décisions — Broker Brain

Journal en ajout seul. Une décision business majeure va aussi dans business-brain `decisions/`.

## 2026-11-30 · Démarrer par les messages et les matchs, pas par la prédiction
- Contexte : deux idées sur la table, un tableau de bord nourri par les e-mails, WhatsApp et notes vocales, et une prédiction probabiliste des routes.
- Choix : la démo et le pilote portent sur la première ; la prédiction est annoncée comme une suite.
- Pourquoi : l'AIS est accessible à tous, l'info privée du broker ne l'est pas ; la prédiction demande un historique qu'on n'a pas encore.
- Ce qui la remettrait en cause : il a déjà un outil qui lit ses messages, ou son segment rend les routes très prévisibles.

## 2026-11-30 · Première étape : réécrire et dédoublonner ses messages WhatsApp
- Contexte : au premier appel, il demande un système simple avant tout tableau de bord. Son travail est surtout de recopier et faire suivre des messages.
- Choix : un agent qui lit ses messages WhatsApp professionnels, les range dans une base, les réécrit dans son format, écarte les doublons et les lui envoie à lui seul. On construit d'abord le moteur hors WhatsApp, sur des messages exportés.
- Pourquoi : c'est ce qu'il utilisera chaque jour, et la base remplie servira aux matchs ensuite. Le branchement à WhatsApp porte un risque (bannissement du numéro) qu'on ne prend qu'une fois la qualité validée.
- Ce qui la remettrait en cause : sa R&D livre déjà la même chose, ou son employeur refuse que les messages passent par un service externe.

## 2026-12-01 · L'essai du branchement se fait directement sur le numéro d'Oscar
- Contexte : le plan prévoyait un essai de la coexistence sur un numéro de test de Thomas. Thomas n'a pas de compte WhatsApp Business et le projet n'est pas payé.
- Choix : pas de numéro de test ; on branche le numéro professionnel d'Oscar, avec lui, en lecture seule au début.
- Pourquoi : moins de travail non payé, et l'essai porte sur le vrai cas.
- Ce qui la remettrait en cause : Oscar ou son employeur refuse ; le branchement perturbe son travail (appareils déconnectés, fonctions désactivées).
