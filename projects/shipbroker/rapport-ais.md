# AIS et plateformes de données maritimes : ce qu'un builder doit savoir avant de parler à un shipbroker

*Rapport préparé le 30/11/2026 pour l'appel de ce soir. Légende : **[vérifié]** = confirmé par une source citée ; **[estimation]** = ordre de grandeur ou raisonnement de ma part, à confirmer.*

---

## 0. En une minute

- L'**AIS**, c'est la radio que chaque navire de commerce doit émettre en continu : qui il est, où il est, où il dit aller. Les données sont gratuites dans leur principe, mais pour les **capter** il faut un récepteur ou un agrégateur.
- La **position** est fiable. La **destination**, l'**ETA** et le **tirant d'eau** sont saisis à la main par l'équipage : souvent faux ou périmés.
- Le métier du broker se joue sur **les jours et semaines à venir** (où et quand un navire sera libre), pas sur la minute. Un retard de quelques heures sur la position ne gêne pas.
- Les grosses plateformes (Kpler/MarineTraffic/Spire, Signal Ocean, Vortexa, Shipfix) mélangent AIS, données portuaires, emails parsés et analystes humains. Leur avantage, c'est la **donnée privée** (emails, listes de positions). C'est exactement ce que ton ami a déjà avec ses coups de fil.
- Un MVP qui suit 20 à 50 navires est faisable pour quelques dizaines à quelques centaines d'euros par mois. Ce qui n'est pas atteignable : la couverture mondiale temps réel et la qualité des modèles de Kpler.

---

## 1. L'AIS en clair

### C'est quoi
L'AIS (Automatic Identification System) est un **transpondeur VHF** à bord, qui diffuse automatiquement l'identité et la position du navire aux autres navires et aux stations à terre. Il a été conçu pour éviter les collisions, pas pour le commerce. Le commerce s'en est emparé ensuite.

**Qui doit l'avoir** (SOLAS, règle V/19) **[vérifié]** :
- tous les navires de **300 GT et plus** en voyage international ;
- les cargos de **500 GT et plus** en navigation nationale ;
- **tous** les navires à passagers, quelle que soit leur taille.
Obligation en vigueur depuis fin 2004. Source : [IMO – AIS transponders](https://www.imo.org/en/OurWork/Safety/Pages/AIS.aspx).

Pour un broker en vrac sec ou en tankers, ça veut dire que **100 % de la flotte qui l'intéresse est équipée** (« Class A »). Les plaisanciers et petits pêcheurs utilisent un « Class B » moins bavard, hors sujet ici.

### Ce que contiennent les messages

| Bloc | Champs | Qui le remplit | Fiabilité |
|---|---|---|---|
| **Statique** | MMSI (identifiant radio à 9 chiffres), n° **IMO** (identifiant à vie du navire, 7 chiffres), nom, indicatif, type de navire, dimensions | Configuré à l'installation | Bonne (sauf fraude) |
| **Voyage** | **Destination** déclarée, **ETA**, **tirant d'eau** actuel (draught), type de cargaison dangereuse | **Saisi à la main** par l'équipage | Médiocre : souvent périmé |
| **Dynamique** | Position (lat/lon), **SOG** (vitesse fond), **COG** (cap fond), cap, taux de giration, **statut nav** (en route, au mouillage, amarré…) | GPS et capteurs, automatique | Très bonne |

### À quelle fréquence **[vérifié pour l'ordre de grandeur]**
Selon la norme ITU-R M.1371, un Class A émet sa position toutes les **2 à 10 secondes** en route (plus vite si rapide ou en virage) et toutes les **3 minutes** au mouillage ou à quai. Les données statiques et voyage partent toutes les **6 minutes**. Le rapport ITU-R M.2084 confirme une plage « ~2 s à 3 min selon l'état dynamique » ([ITU-R M.2084](https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-M.2084-2007-PDF-E.pdf)).

### Comment c'est reçu
- **Terrestre** : des antennes à terre captent les navires en portée VHF, à vue d'horizon. Portée typique de **15 à 40 milles nautiques** selon la hauteur de l'antenne ; on lit parfois « ~40-50 nm » pour une antenne haute **[vérifié : fourchette selon les sources]** ([Spire – AIS data quality](https://spire.com/?p=15324), [arXiv survey](https://arxiv.org/pdf/1606.00981)). Les sites grand public reposent sur des milliers d'antennes de bénévoles.
- **Satellite (S-AIS)** : des petits satellites en orbite basse captent les messages en plein océan. Un satellite à 600 km « voit » un disque de rayon d'environ 1 400 nm ([arXiv – Space-based surveillance](https://arxiv.org/pdf/2011.11304)). Contrepartie : dans les zones très denses (Manche, Singapour), les messages se percutent et le satellite en perd une partie.

### Les faiblesses connues
1. **Destination libre** : texte tapé à la main, sans format imposé (« CASABLANCA », « MACAS », « MA CAS »). Souvent **« FOR ORDERS »** : le navire attend les instructions de l'affréteur, ce qui est justement l'info intéressante qu'on n'a pas.
2. **Tirant d'eau périmé** : l'équipage oublie de le mettre à jour après chargement ou déchargement.
3. **ETA approximative**, parfois jamais mise à jour.
4. **Spoofing** : fausses positions (Golfe persique, mer Noire, flotte fantôme russe ou iranienne).
5. **Dark ships** : AIS éteint volontairement (sanctions, transbordements discrets). Le vrac et le tanker « mainstream » d'un broker classique sont rarement concernés, mais ça existe.
6. **Trous de couverture** au large (voir §3).

---

## 2. Comment on s'y branche

On ne se « branche » pas sur l'AIS comme sur une API centrale : il n'y a **pas de serveur officiel mondial**. Soit on capte la radio soi-même, soit on passe par quelqu'un qui agrège les antennes et les satellites.

### Option A : son propre récepteur
- **dAISy HAT** (Raspberry Pi) : environ **76 £ / 75 $** ; **dAISy 2+** double canal : environ **114 £ / 119 $**, qui capte ~40 % de messages en plus **[vérifié]** ([The Pi Hut](https://thepihut.com/products/daisy-hat-ais-receiver-for-the-raspberry-pi), [Reach.dog/Wegmatt](https://reach.dog/shop/wegmatt/products/daisy-2-dual-channel-ais-receiver-with-nmea-0183)). Ou une clé **RTL-SDR** (~30-40 €) avec le logiciel AIS-catcher.
- Intérêt réel pour un broker : **quasi nul** pour suivre la flotte (portée ~30 nm), **sauf** comme ticket d'entrée pour AISHub (option B).

### Option B : agrégateurs gratuits

| Source | Ce que c'est | Limites | Statut |
|---|---|---|---|
| **[aisstream.io](https://aisstream.io/documentation)** | WebSocket gratuit, flux mondial (terrestre), filtre par zone géographique et par **MMSI** | Bêta, **aucune SLA**, modèle de données « NOT stable » ; terrestre uniquement, donc des trous au large | **[vérifié]** |
| **[AISHub](https://www.aishub.net/api)** | Échange de données : tu partages le flux de ton antenne, tu reçois une clé API sur l'agrégat mondial | Il faut une antenne qui tourne avec un uptime correct ; rafraîchissement limité | **[vérifié]** pour le principe ; seuils exacts non publiés |
| **[Global Fishing Watch API](https://globalfishingwatch.org/our-apis/documentation/docs/license-rate-limits)** | Présence AIS par grille, événements portuaires, historique depuis 2012 | **Non commercial uniquement** (CC BY-NC 4.0), délai de **72 à 96 h**, pas de positions individuelles brutes dans le dataset de présence | **[vérifié]** → inutilisable pour un business de brokerage |
| **[Kystverket / BarentsWatch](https://developer.barentswatch.no/docs/AIS/live-ais-api)** (Norvège) | API live gratuite (licence NLOD), avec inscription | Eaux norvégiennes, 14 derniers jours | **[vérifié]** |
| **[NOAA MarineCadastre](https://marinecadastre.gov/ais)** (USA) | Historique AIS des eaux US, GeoParquet 2024-2025, domaine public (CC0) | **Pas de live**, US seulement | **[vérifié]** |
| **[Danish Maritime Authority](https://www.dma.dk/safety-at-sea/navigational-information/ais-data)** | Historique AIS danois gratuit | Danemark ; la station terrestre est passée sous l'Agence danoise de gestion des urgences, les pages ont pu bouger | **[vérifié]** |

Les sources nationales servent surtout à **entraîner un modèle sur l'historique**, pas à suivre un Supramax au large du Brésil.

### Option C : APIs commerciales

| Fournisseur | Propriétaire (au 30/11/2026) | Prix | Statut |
|---|---|---|---|
| **MarineTraffic** (+ FleetMon) | **Kpler**, depuis février 2023 | Crédits ou abonnement API, **sur devis** ; abonnements web grand public à partir d'environ 10 £/mois | **[vérifié]** propriété ; prix API non publiés ([support MT](https://support.marinetraffic.com/en/articles/9552796-manage-your-api-services), [G2](https://g2.com/products/kpler-marinetraffic/pricing)) |
| **Spire Maritime** (S-AIS, ex-exactEarth) | **Kpler**, acquisition clôturée le **25/04/2025** pour ~241 M$ ; la CMA britannique a conclu le 25/07/2025 que l'opération « ne relève pas » du contrôle des concentrations | Sur devis (entreprise) | **[vérifié]** ([Kpler](https://kpler.com/blog/kpler-completes-acquisition-of-spire-maritime-strengthening-maritime-intelligence-capabilities), [CMA](https://www.gov.uk/cma-cases/kpler-slash-spire-global-merger-inquiry)) |
| **VesselFinder API** | Indépendant (Bulgarie) | Crédits débités uniquement sur données renvoyées, ou abonnement ; essai gratuit sur demande | **[vérifié]** modèle ; tarif non publié ([FAQ](https://api.vesselfinder.com/docs/faq.html)) |
| **Datalastic** | Indépendant | Pas de free tier ; Starter 20 000 crédits/mois, Growth 80 000, Developer Pro illimité ; 1 crédit ≈ 1 navire renvoyé ; essai de 2 semaines | **[vérifié]** structure ([pricing](https://datalastic.com/pricing/)) ; prix en € non affichés sans JS. **[estimation]** de l'ordre de 100 à 300 €/mois pour Starter, d'après mes souvenirs |
| **MyShipTracking, AISHub API pro, etc.** | Divers | Petits forfaits | Non vérifié en détail |

**Ordres de grandeur [estimation]** : petite API pour quelques dizaines de navires, **50 à 300 €/mois**. Licence Kpler, Signal ou Vortexa pour un desk : **dizaines de milliers de $/an**, et plus.

### Ce que les humains regardent
**MarineTraffic** (le plus connu des brokers), **VesselFinder**, **MyShipTracking**, FleetMon (absorbé par MarineTraffic). Ce sont des cartes construites sur ces mêmes flux. Ton ami les utilise sûrement déjà sur son téléphone.

> Note marché : Kpler contrôle désormais MarineTraffic, FleetMon, Spire Maritime et exactEarth, et a levé **1 milliard $ auprès de Sixth Street** ([Maritime Executive](https://maritime-executive.com/article/kpler-secures-1-billion-investment-from-sixth-street)). Le marché est très concentré, et dépendre d'un seul fournisseur est un vrai risque.

---

## 3. Latence et couverture

| | Terrestre | Satellite |
|---|---|---|
| Latence | < 1 min | De ~1 min (offre « temps réel » premium) à ~10-50 min selon le fournisseur ; plusieurs heures en cas de trous |
| Fréquence de mise à jour effective | Quasi continue près des côtes | Quelques positions par heure au large, avec des trous possibles de plusieurs heures |
| Zones | Côtes, ports, détroits | Océans |

**[vérifié, chiffres fournisseurs]** : Spire cite une médiane d'environ 11 min sur les grandes routes pour son S-AIS amélioré ; d'autres sources comparent 48 min pour le S-AIS standard à moins d'une minute pour le temps réel ([Spire](https://spire.com/?p=15324), [Kpler blog](https://www.kpler.com/es/blog/from-shorelines-to-the-open-oceans-full-visibility-with-ais-vessel-tracking), [AXSMarine](https://public.axsmarine.com/blog/ais-vessel-location-vs-satellite-tracking)). Ce sont des chiffres marketing.

**Avec un flux gratuit terrestre (aisstream)**, un navire au milieu de l'Atlantique peut « disparaître » 5 à 10 jours, puis réapparaître à l'approche des côtes **[estimation]**.

**Ce que ça veut dire pour un broker** : ce n'est pas grave. Ce qui compte, c'est :
1. l'**arrivée** au port (visible en terrestre) ;
2. le **départ** et le tirant d'eau au départ (visible en terrestre) ;
3. l'**estimation de la date de fin d'opération**, donc de la date où le navire sera « open ».
Une projection vitesse × distance comble les trous au large. Une précision de **± 1 à 3 jours** suffit pour pitcher un cargo.

---

## 4. Savoir si un navire est chargé ou lège

### Le principe
Un navire chargé s'enfonce. L'AIS donne le **tirant d'eau déclaré** (draught). Les caractéristiques du navire (bases comme Equasis, gratuite sur inscription, ou fiches commerciales) donnent son **tirant d'eau d'été max** (summer draught) **[vérifié : Equasis gratuit, connu]**.

**Taux de chargement approximatif** :

```
ratio ≈ (draught_AIS − draught_ballast) / (draught_été − draught_ballast)
```

**Tirants d'eau de ballast typiques [estimation, règles empiriques]** :
- Vraquiers (Handysize à Capesize) : ballast ≈ **45-55 %** du tirant d'été (Supramax ~6,5-7,5 m ; Capesize ~8-9 m pour ~18 m d'été) ;
- Tankers : ballast ≈ **50-60 %** du tirant d'été (MR ~6-7 m pour ~12-13 m ; VLCC ~10-12 m pour ~22 m).

### Exemple chiffré
Supramax de 58 000 dwt, tirant d'été **12,8 m**, ballast pris à **6,8 m**.

| Moment | Draught AIS | Calcul | Lecture |
|---|---|---|---|
| Arrivée à Iskenderun | 12,6 m | (12,6−6,8)/(12,8−6,8) = **0,97** | Plein |
| Départ 5 jours plus tard | 7,1 m | (7,1−6,8)/6,0 = **0,05** | Lège → a **déchargé** |

Une baisse de 5,5 m entre l'arrivée et le départ signifie qu'il a déchargé. Une hausse signifie qu'il a chargé. En gros, **1 cm ≈ 55-65 t** pour un Supramax (TPC) **[estimation]**, donc ces 5,5 m représentent environ 50 000 t de cargaison.

### Deuxième signal : le type de terminal
Un navire amarré à un **terminal d'import** (centrale à charbon, silo d'import de grain) **décharge**. À un **terminal d'export** (phosphate à Jorf Lasfar, minerai au Brésil, grain à Rouen), il **charge**. Les plateformes ont des polygones de terminaux qualifiés. Pour un MVP, une table de 50 à 100 terminaux faite à la main dans la zone de ton ami suffit.

### Pièges
- Draught **non mis à jour** : un navire sort chargé avec le draught d'arrivée. Il faut croiser avec le terminal et la **durée d'escale** (décharger 50 000 t prend plusieurs jours, pas 6 heures).
- **Chargement partiel** (ratio de 0,6 à 0,8) : fréquent, et ce n'est pas une erreur.
- Mesures **eau douce/eau de mer** et assiette (trim) : bruit de ±0,2-0,3 m.

---

## 5. Les logiciels du secteur

| Acteur | Positionnement | Entrées | Sorties |
|---|---|---|---|
| **Kpler** (+ MarineTraffic, FleetMon, Spire Maritime) | Intelligence matières premières et fret, leader | AIS terrestre et satellite propriétaire, données portuaires, douanes et connaissements, rapports d'agents, analystes | Flux de cargaisons par pays, inventaires, destinations prédites, vue fret |
| **Vortexa** | Énergie (pétrole, gaz, produits) et fret tanker | AIS, données portuaires, ML, analystes ; a ajouté des prévisions de taux de fret en 2026 (source unique) | Flux pétroliers, positions des tankers, prévisions de fret |
| **Signal Ocean** (Signal Group) | **Outil de chartering** pour brokers et armateurs (tankers, puis vrac sec en 2021 avec le broker SSY) | AIS, **listes de tonnage et de cargaisons extraites des emails**, taux de fret, coûts portuaires | **Tonnage list** avec date, port et zone d'ouverture prédits ([SDK](https://signaloceansdk.github.io/SignalSDK/tonnage_list)) |
| **Shipfix** (Veson Nautical depuis décembre 2023) | Parse la **boîte mail** des brokers et affréteurs : ordres de cargaison, positions | Emails (NLP) | Marché structuré : qui cherche quoi, quels navires sont open |
| **MarineTraffic / VesselFinder** | Suivi grand public ou pro | AIS | Cartes, alertes d'arrivée et de départ, API |
| **Baltic Exchange** (groupe SGX) | **Indices de fret** de référence (BDI, BSI pour Supramax…) | Panels de brokers qui soumettent des estimations quotidiennes | Indices, base des contrats à terme sur le fret (FFA) |

Sources : [Signal platform](https://www.thesignalgroup.com/signal-ocean/platform), [Signal dry bulk](https://thesignalgroup.com/newsroom/signal-oceans-technology-now-available-for-dry-bulk-shipping), [Veson/Shipfix](https://www.rivieramm.com/news-content-hub/veson-nautical-acquires-shipfix-shipping-software-platform-78970), [Vortexa funding](https://splash247.com/morgan-stanley-leads-34m-fundraiser-at-vortexa/). Baltic Exchange/SGX (rachat en 2016) : connu, non re-vérifié.

### Comment ils prédisent destination et « open position »

1. **Reconstituer les escales** : on transforme les positions AIS en une suite d'escales (port, terminal, entrée et sortie, draught avant et après). Ça donne une table `port_calls`.
2. **Étiqueter chaque escale** : chargement ou déchargement (draught et terminal), cargaison probable (type de terminal, douanes).
3. **Probabilités de transition (Markov)** : sur des années d'historique, pour un **type de navire** donné, après une décharge dans la **région A**, où charge-t-il ensuite ? Exemple : « Supramax déchargeant en Méditerranée orientale → prochain chargement : Méditerranée occidentale/Afrique du Nord 35 %, mer Noire 30 %, Golfe/Inde 20 %, autre 15 % ». On affine **par armateur** : chaque armateur a ses routines, ses contrats et ses zones préférées.
4. **Modèles ML** (gradient boosting, séquences) : on ajoute les features saison, taux de fret par bassin, âge et taille du navire, cap juste après le départ, destination AIS (quand elle n'est pas « FOR ORDERS »), vitesse (un navire lent ou au mouillage attend des ordres).
5. **Date d'ouverture** = ETA au port de décharge + durée d'opération (modèle par port et terminal) ± incertitude.
6. **Fusion avec la donnée privée** : c'est là que Signal et Shipfix gagnent. Un email « MV X open Casablanca 12-15 Dec » écrase la prédiction du modèle.

**Le point clé pour ton ami** : la valeur n'est pas dans l'AIS (que tout le monde a), mais dans l'**information privée structurée** et dans la **vitesse** pour la croiser avec l'AIS.

---

## 6. Exemple concret de bout en bout

*Noms et chiffres fictifs mais plausibles.*

**Jour J (lundi 30/11).** Ton ami appelle Nikos, de *Kalliope Shipping* (Athènes, armateur fictif), pour autre chose. En passant, Nikos dit : « Le *Aurora Bay* finit sa décharge de charbon à Iskenderun ; on va probablement le repositionner vers l'Afrique du Nord, on n'aime pas la mer Noire en ce moment. »

### Ce que le cerveau stocke
Après l'appel, ton ami dicte une note vocale. Un LLM l'extrait en JSON :

```json
{"type":"gossip","date":"2026-11-30","source":"Nikos / Kalliope Shipping",
 "vessel":"AURORA BAY","imo":"9XXXXXX",
 "claim":"repositionnement probable vers l'Afrique du Nord",
 "confidence_source":"moyenne (habituellement fiable)","expires":"2026-12-20"}
```

Le cerveau contient aussi :
- **navires suivis** : *Aurora Bay*, Supramax de 58 000 dwt, tirant d'été 12,8 m, armateur Kalliope ;
- **ordres de cargaison** (déjà notés par ton ami lors d'appels avec des affréteurs) : *« Atlas Agri » : 50 000 t ±10 % d'engrais DAP, chargement à Jorf Lasfar (près de Casablanca), laycan 10-16/12, destination Brésil, chercher un Supramax ou un Ultramax*.

### Ce que le cerveau calcule
1. **AIS** (aisstream, filtré sur le MMSI) : amarré à Iskenderun depuis le 26/11 ; draught 12,6 m à l'arrivée, mis à jour à 9,4 m aujourd'hui → ratio passé de 0,97 à 0,43. **La décharge est en cours.**
2. **Fin de décharge** : environ 26 000 t restantes ; le terminal décharge ~10 000 t/jour d'après l'historique → **fin estimée le 03/12**.
3. **Prior historique** (transitions Markov, Supramax, après une décharge en Méditerranée orientale, mois de décembre) : Méditerranée occidentale/Afrique du Nord **35 %**. Pour **cet armateur** sur ses 18 dernières escales : **60 %**.
4. **Ajout du gossip** : on le traite comme un indice qui multiplie les chances par ~2,5 (rapport de vraisemblance fixé selon la fiabilité de la source). 60 % (cote 1,5) × 2,5 = cote 3,75 → **≈ 79 %**.
5. **ETA d'ouverture** : Iskenderun → Jorf Lasfar ≈ 2 250 nm à 12 nœuds ≈ **7,8 jours**. Départ le 03/12 (±1) → arrivée vers le **11/12 ± 3 jours**.
6. **Matching** : l'ordre *Atlas Agri* (Jorf Lasfar, laycan 10-16/12, Supramax) recouvre la fenêtre 08-14/12. **Score de match élevé.**

### Ce que le dashboard affiche
```
⚑ MATCH PROBABLE  — score 0.78
AURORA BAY (Supramax 58k, Kalliope)   open prévu : Jorf Lasfar/Casa ~11 déc ±3j
  ├ AIS : en décharge à Iskenderun, draught 12,6 → 9,4 m (43 %)
  ├ Historique armateur : 60 % vers Méd. Ouest/Afrique du Nord
  └ Gossip Nikos 30/11 : « Afrique du Nord probable »  → 79 %
CARGO : Atlas Agri – 50k DAP Jorf Lasfar → Brésil, laycan 10-16 déc
ACTION : appeler Nikos (proposer le cargo) + Atlas Agri (proposer le navire)
```

### Le gain
Ton ami appelle les deux parties le **30/11 ou le 01/12**. Kalliope ne diffusera vraisemblablement le navire « open Med » dans ses listes de positions qu'autour du **04-05/12**, une fois la décharge finie. Il a 3 à 5 jours d'avance sur les autres brokers.

**Commission [estimation]** : affrètement au voyage de 50 000 t × ~30 $/t (Jorf Lasfar → Brésil) = 1,5 M$ de fret × 1,25 % ≈ **18 750 $**. En time-charter trip à ~15 000 $/jour sur ~35 jours (525 000 $), on tomberait plutôt à ~6 500 $. Une seule affaire de ce type paie plusieurs années de MVP.

---

## 7. Ce qui est faisable pour un MVP

### Stack la moins chère et réaliste (20 à 50 navires)

| Brique | Choix | Coût mensuel |
|---|---|---|
| Positions live | **aisstream.io** filtré sur les MMSI de la flotte suivie, sur un petit VPS | 0 € + VPS ~5-10 € |
| Trous au large et fiabilité | **Datalastic Starter** ou crédits **VesselFinder**, en secours (1 appel par navire toutes les quelques heures) | ~100-300 € **[estimation]** |
| Fiches navires (dwt, tirant d'été) | Equasis (gratuit, manuel) ou endpoint « vessel info » de l'API payante | 0 € |
| Stockage | SQLite/Postgres : tables `vessels`, `positions`, `port_calls`, `gossip`, `cargo_orders`, `matches` | 0 € |
| Saisie du gossip | Note vocale ou WhatsApp → transcription → LLM qui extrait du JSON | ~10-30 € d'API LLM |
| Escales et terminaux | Polygones de ports et terminaux faits main pour sa zone de marché | Temps |
| Prédiction v1 | Règles et probabilités historiques **construites à partir de ses propres notes** et de l'historique AIS accumulé | 0 € |
| Dashboard | Streamlit ou petite page web, alertes Telegram ou email | 0 € |

Budget total **[estimation]** : de **~20 € à ~350 €/mois** selon qu'on paie ou non une API de secours. Délai pour un prototype utilisable : **2 à 4 semaines** de travail en soirée.

### Hors de portée (au moins au début)
- **Couverture mondiale de toute la flotte** avec du satellite temps réel : coûts entreprise.
- **Matrices de transition robustes sur des années** et toute la flotte : il faudrait un historique AIS mondial payant. Contournement : commencer par **sa niche** (un type de navire, deux ou trois bassins) et accumuler.
- **Données douanières et connaissements**, flux de cargaisons par pays : c'est le cœur de métier de Kpler et Vortexa.
- **Parsing de la boîte mail des concurrents** : Shipfix/Signal le font avec les emails de leurs clients. Ton ami peut le faire **pour sa propre boîte mail**. C'est probablement la deuxième brique à plus forte valeur après le gossip téléphonique.

### Points à discuter ce soir
- **Confidentialité** : le gossip est son actif. Hébergement privé, pas de partage, attention aux CGU des APIs (redistribution interdite).
- **Discipline de saisie** : le cerveau ne vaut que ce qu'on y met. La note vocale de 30 secondes après chaque appel est la vraie fonctionnalité.
- **Taille de la niche** : quels types de navires, quels bassins, combien d'armateurs suivis.
- **Mesure** : garder chaque prédiction et la comparer à la réalité. C'est ce qui permettra de calibrer les pourcentages.

---

## 8. Glossaire

| Terme | Sens |
|---|---|
| **AIS** | Système d'identification automatique : radio VHF de position et d'identité |
| **MMSI / IMO** | ID radio (peut changer) / ID permanent du navire |
| **SOG / COG** | Vitesse fond / route fond |
| **Draught** | Tirant d'eau : profondeur de la coque sous l'eau |
| **Summer draught** | Tirant d'eau max autorisé (chargé) |
| **Ballast / lège** | Navire vide, lesté d'eau de mer |
| **DWT** | Port en lourd : capacité de charge totale en tonnes |
| **Supramax / Ultramax** | Vraquiers de ~50-60k / ~60-66k dwt |
| **Open (position)** | Port et date où le navire sera libre pour un nouveau contrat |
| **Position list / tonnage list** | Liste diffusée par les armateurs ou brokers des navires open |
| **Cargo order** | Demande d'un affréteur : cargaison, ports, laycan |
| **Laycan** | Fenêtre de dates où le navire doit se présenter au chargement |
| **Fixture** | Contrat d'affrètement conclu |
| **Voyage charter / Time charter (TCT)** | Paiement à la tonne transportée / paiement à la journée |
| **Charterer / Owner** | Affréteur (a la cargaison) / Armateur (a le navire) |
| **Address commission / brokerage** | Commissions déduites du fret (~1,25 % par broker en général) |
| **FOR ORDERS** | Destination AIS indiquant que le navire attend ses instructions |
| **S-AIS** | AIS reçu par satellite |
| **Dark ship** | Navire qui a éteint son AIS |
| **BDI / BSI** | Baltic Dry Index / Baltic Supramax Index (indices de fret) |
| **FFA** | Contrat à terme sur le fret, réglé sur les indices du Baltic |

---

### Non vérifié ou à confirmer
- Les tarifs exacts de Datalastic, VesselFinder API, MarineTraffic API et Spire (non publiés, ou affichés seulement avec JS ou sur devis).
- La latence réelle d'aisstream.io (un tiers parle de 1 à 3 min ; aucune source officielle).
- Les tirants d'eau de ballast et le TPC : règles empiriques, pas des sources.
- Les news Vortexa 2026 (financement de 50 M$ avec Oxford Finance, prévisions de fret) : source unique.
- La date du rachat de Shipfix : décembre 2023 pour la majorité des sources ; une source dit juillet 2025.
- Les intervalles ITU-R M.1371 : cités de mémoire de la norme, cohérents avec ITU-R M.2084 (la page USCG NAVCEN était inaccessible).
