# Fiche d'appel — pote ship broker

**But de l'appel :** comprendre son workflow, repérer où l'info arrive trop tard, et repartir avec un pilote concret et une définition chiffrée de « ça marche ».

> Les **questions en gras** sont les principales. Les puces en dessous servent d'inspiration : à piocher si le moment s'y prête, pas à dérouler.

---

## 1. Son quotidien

**1. Quel segment, quelles tailles de bateaux, quelles régions ?**
- Vrac sec (Capesize, Panamax, Supramax, Handy) ? Pétroliers ? Gaz ?
- Quelles marchandises : céréales, charbon, minerai, engrais, produits pétroliers ?
- Quelles routes reviennent tout le temps ? Méditerranée, Afrique de l'Ouest, mer Noire, Brésil ?
- Combien de bateaux « vivants » il a en tête à un instant donné ? 20 ? 200 ?

**2. Il bosse côté owner ou côté charterer ? Salarié ou indépendant ?**
- Comment se partage la commission quand il y a deux brokers ?
- Il a des clients exclusifs, ou c'est le marché ouvert ?
- Sa boîte a ses propres outils, ou chacun se débrouille ?
- Combien de collègues ? Qui fait quoi ?

**3. Une journée type : combien d'appels, d'e-mails, de messages ?**
- Combien de position lists et de cargo orders reçus par jour ?
- Quel canal pour quoi : téléphone, e-mail, WhatsApp, Skype, Bloomberg, ICE chat ?
- À quel moment de la journée ça s'emballe ? Fuseaux horaires ?
- Qu'est-ce qu'il fait en premier en arrivant le matin ?
- Combien de temps passé à trier des e-mails, plutôt qu'à vendre ?

**4. Aujourd'hui, où vit l'info ?**
- Sa tête, Excel, un CRM, Outlook, des notes papier, des post-it ?
- Comment il retrouve « ce que m'a dit l'owner X il y a 3 semaines » ?
- Est-ce qu'il partage ses infos avec ses collègues ? Comment ?
- Qu'est-ce qui se perd quand il part en vacances ?

---

## 2. L'argent et le flux d'affaires

**5. Combien de fixtures par mois ? Une commission typique ?**
- Commission en % ou en montant fixe ? 1,25 % du fret ?
- Écart entre un petit et un gros deal ?
- Saisonnalité : des mois creux, des mois de rush ?
- Combien de propositions pour une fixture conclue ?

**6. Une affaire ratée récemment parce qu'il a eu l'info trop tard ?**
- Combien de jours de retard ? Qui l'a eue avant lui, et comment ?
- Combien ça lui a coûté ?
- Ça arrive combien de fois par mois, à son avis ?

**7. Une affaire gagnée parce qu'il avait l'info avant les autres ?**
- D'où venait l'info : un appel, un ragot, MarineTraffic, l'intuition ?
- Combien de temps d'avance il avait ?
- Est-ce qu'il pourrait reproduire ce coup-là, ou c'était de la chance ?
- *C'est ce cas-là qu'on veut automatiser : le faire raconter en détail.*

---

## 3. L'information

**8. Quelle info est la plus précieuse, et la plus périssable ?**
- Une position open ? Un cargo order ? Un bateau qui a du retard ? Un taux de fret ?
- Au bout de combien de temps une info ne vaut plus rien ? 1 heure, 1 jour, 1 semaine ?
- Quelle info est publique, laquelle n'existe que dans les appels ?

**9. Il utilise déjà un outil ? Qu'est-ce qui lui manque ?**
- MarineTraffic, VesselFinder, Signal Ocean, Shipfix, Kpler, l'outil interne de sa boîte ?
- Qui paie, combien ?
- Qu'est-ce qu'il aimerait que ça fasse et que ça ne fait pas ?
- Il a déjà testé un outil puis abandonné ? Pourquoi ?

**10. Comment il devine aujourd'hui où un bateau va aller ?**
- Quels indices il lit : historique de l'owner, saison, marché du fret, la zone de déchargement ?
- Il regarde le tirant d'eau, la destination AIS, l'ETA ?
- Certains owners sont prévisibles ? D'autres pas du tout ?
- S'il devait me l'apprendre en 5 règles, ce serait quoi ?
- Il se trompe souvent ? Sur quoi ?

---

## 4. Les contraintes

**11. Confidentialité : il a le droit de mettre les infos clients dans un outil externe ?**
- Sa boîte a une politique IT, des règles de compliance ?
- Ça le gêne si c'est dans le cloud ? Si c'est chez lui sur son ordi ?
- Qu'est-ce qui serait grave si ça fuitait ?

**12. Les « vieux » : l'outil doit marcher pour lui seul, ou être adopté par ses collègues ?**
- Qui décide d'un outil dans sa boîte ?
- Il voudrait garder son avantage pour lui, ou le partager ?
- Qu'est-ce qui ferait que ses collègues l'utilisent sans qu'on les force ?

**13. Il est prêt à dicter 30 secondes après chaque appel ? À transférer ses e-mails ?**
- Il dicterait sur téléphone, sur ordi, sur WhatsApp ?
- Combien d'efforts max par jour avant que ça le saoule ?
- Il préfère un dashboard à ouvrir, ou des alertes qui viennent à lui ?
- Mobile ou desktop pendant la journée ?

**14. Si ça marche, il paie combien, ou on fait quel deal ?**
- Abonnement ? Pourcentage sur les fixtures attribuées ? Gratuit contre retours au début ?
- Sa boîte pourrait payer ? D'autres brokers seraient intéressés ?
- Il voit un produit à revendre, ou un outil perso ?

---

## 5. Comment on sait que ça marche

**À construire ensemble pendant l'appel.** L'idée : fixer **un chiffre avant de commencer** (la baseline), puis un objectif pour un pilote de 4 à 6 semaines.

### Mots-clés à sortir
- **Baseline** : son état actuel, mesuré *avant* l'outil. Sans ça, impossible de prouver quoi que ce soit.
- **Métrique principale (north star)** : *un* chiffre qui compte vraiment, par exemple les commissions par mois.
- **Indicateurs avancés et indicateurs retardés** : les fixtures sont rares et irrégulières (indicateur retardé). Il faut aussi des signaux qui bougent chaque semaine (indicateurs avancés).
- **Lead time** : l'avance sur le marché, en jours.
- **Taux de conversion** : propositions → négociations → fixtures.
- **Attribution** : « est-ce que tu l'aurais eu sans l'outil ? »
- **Calibration** : quand l'outil dit 70 %, ça arrive vraiment 7 fois sur 10 ?
- **Critère d'arrêt (kill criterion)** : en dessous de tel seuil au bout de X semaines, on arrête ou on pivote.

### Les métriques possibles

| Niveau | Métrique | Exemple d'objectif |
|---|---|---|
| Business (retardée) | Fixtures par mois, commissions par mois | +1 fixture par mois |
| Business | Affaires ratées faute d'info | divisé par 2 |
| Avance (avancée) | Jours d'avance sur la position list | 3 jours ou plus en moyenne |
| Avance | Correspondances bateau ↔ cargo proposées par l'outil, puis appelées, puis conclues | 10 → 5 → 1 par mois |
| Prédiction | % de bateaux dont la région d'ouverture est juste à ±3 jours | 60 % ou plus |
| Temps | Heures par jour passées à trier e-mails et listes | −1 h par jour |
| Adoption | Notes dictées par jour, ouvertures du dashboard | 5 notes par jour tenues sur 4 semaines |

### Questions pour réfléchir ensemble
**A. Qu'est-ce qui te ferait dire « ça valait le coup » dans 2 mois ?**
- Un chiffre précis, ou une sensation ?
- Combien de fixtures en plus pour que ça rembourse le temps investi ?

**B. Comment tu mesures tes résultats aujourd'hui ?**
- Tu sais combien tu as fait le mois dernier ? L'an dernier ?
- Tu notes les affaires ratées ? On pourrait commencer cette semaine.

**C. Comment on saura que c'est grâce à l'outil ?**
- On marque chaque deal : « venu de l'outil » ou pas ?
- Tu notes « je l'aurais su sans l'outil : oui ou non » à chaque match ?
- On compare avec un collègue qui ne l'utilise pas ?

**D. Sur quelle durée, et avec quel périmètre ?**
- Un pilote sur les 20 bateaux que tu suis le plus ?
- 4 semaines suffisent vu la fréquence des fixtures, ou faut-il 3 mois ?
- Quel seuil pour dire stop ?

**E. Qu'est-ce qui compte le plus pour toi : gagner plus, gagner du temps, ou moins stresser ?**
- Si c'est le temps : on mesure les heures.
- Si c'est l'argent : on mesure les fixtures et le lead time.

---

## 6. Pour conclure

**15. « Si je te fais un prototype en 2 semaines sur 20 bateaux que tu suis, tu le testes ? »**
- Il peut m'envoyer une position list et quelques cargo orders anonymisés cette semaine ?
- Une liste des 20 bateaux (noms ou IMO) à suivre ?
- On se fixe un point dans 2 semaines ?
- On se met d'accord sur la métrique et la baseline avant de commencer ?

---

### À ne pas oublier
- Ne pas promettre « où va le bateau » : promettre des **probabilités par région**.
- Son avantage, c'est **son info privée** (les ragots), pas l'AIS que tout le monde a.
- Sortir de l'appel avec : **segment, volume de messages, 1 histoire d'affaire gagnée, 1 métrique, 1 date de pilote.**
