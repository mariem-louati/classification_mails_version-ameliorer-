# ✉️ Classification automatique des courriers électroniques

> **Sujet 3 – Classification automatique des courriers électroniques**
> Analyser les e-mails reçus et les classer automatiquement : réclamation, demande d'information, demande de rendez-vous, demande administrative ou urgence.
> *IA : LLM ou NLP + classification.*

Ce projet est un site web qui lit un e-mail en français et dit à quelle catégorie il appartient, avec un pourcentage de confiance. Il distingue les **5 catégories du sujet** et une **6e catégorie « Spam / Hors sujet »** pour tout ce qui n'est pas un vrai e-mail (un simple « hello », du charabia, de la publicité, du bavardage personnel…).

Il est né de la **fusion de deux projets** (deux jeux de données et deux modèles) pour obtenir un système qui fonctionne sur des e-mails de styles très différents.

---

## ✅ Respect du cahier des charges

| Exigence du sujet | Comment le projet la respecte | Où le voir |
|---|---|---|
| Choisir les technologies qui conviennent | Python, Flask, scikit-learn, HTML/CSS/JavaScript, fichier CSV | [§17](#17--technologies-rôle-et-justification-de-chaque-choix) |
| Expliquer à quoi sert chaque bibliothèque | Tableau « à quoi il sert » pour chaque outil | [§17](#17--technologies-rôle-et-justification-de-chaque-choix) |
| Justifier ses choix (pourquoi cet outil plutôt qu'un autre) | Colonne « pourquoi lui plutôt qu'un autre » + pourquoi pas un LLM | [§17](#17--technologies-rôle-et-justification-de-chaque-choix), [§5.5](#5--la-méthode) |
| Créer une interface simple, moderne et facile à utiliser | Site à une page, exemples cliquables, résultat coloré, barres animées, adapté au téléphone | [§10](#10--le-site-web) |
| Utiliser réellement une technique d'IA, avec choix expliqués | NLP : TF-IDF + régression logistique entraînée sur 2 310 e-mails | [§5](#5--la-méthode) |
| Réaliser des tests pour vérifier le fonctionnement | 27 tests automatiques + évaluation sur 3 jeux de test | [§18](#18--tests-de-lapplication), [§7](#7--résultats-détaillés) |
| Présenter les résultats obtenus | Notes, rapport par catégorie, matrice de confusion, erreurs | [§3](#3--résultats-en-un-coup-dœil), [§7](#7--résultats-détaillés), [§8](#8--la-matrice-de-confusion), [§9](#9--analyse-des-erreurs) |
| Présenter les problèmes rencontrés | 10 problèmes réels, leur cause et leur solution | [§19](#19--problèmes-rencontrés-et-solutions) |

---

## 📑 Table des matières

1. [Objectif du projet](#1--objectif-du-projet)
2. [Les 6 catégories](#2--les-6-catégories)
3. [Résultats en un coup d'œil](#3--résultats-en-un-coup-dœil)
4. [Les données](#4--les-données)
5. [La méthode (NLP + classification + règles de sécurité)](#5--la-méthode)
6. [Les étapes du projet](#6--les-étapes-du-projet)
7. [Résultats détaillés](#7--résultats-détaillés)
8. [La matrice de confusion](#8--la-matrice-de-confusion)
9. [Analyse des erreurs](#9--analyse-des-erreurs)
10. [Le site web](#10--le-site-web)
11. [Structure du projet](#11--structure-du-projet)
12. [Installation et lancement (VS Code)](#12--installation-et-lancement-vs-code)
13. [Mise en ligne](#13--mise-en-ligne)
14. [Personnaliser le site](#14--personnaliser-le-site)
15. [Limites et améliorations possibles](#15--limites-et-améliorations-possibles)
16. [Glossaire](#16--glossaire)
17. [Technologies, rôle et justification de chaque choix](#17--technologies-rôle-et-justification-de-chaque-choix)
18. [Tests de l'application](#18--tests-de-lapplication)
19. [Problèmes rencontrés et solutions](#19--problèmes-rencontrés-et-solutions)

---

## 1. 🎯 Objectif du projet

Une entreprise, une université ou un service client reçoit chaque jour des dizaines ou des centaines d'e-mails. Les trier à la main prend du temps, et un message **urgent** peut rester perdu au milieu des autres.

**Objectif :** construire un système d'intelligence artificielle qui :

1. **lit** automatiquement le texte d'un e-mail en français ;
2. **le classe** dans l'une des 5 catégories du sujet ;
3. **écarte** ce qui n'est pas un vrai e-mail (catégorie « Spam / Hors sujet ») au lieu de l'obliger à entrer dans une catégorie ;
4. **indique sa confiance**, pour que l'humain sache quand vérifier ;
5. est **accessible en ligne** via un site web, pas seulement sur un ordinateur ;
6. peut **traiter une boîte mail entière d'un coup** (analyse en lot) et fournir des chiffres : nombre et pourcentage d'e-mails par catégorie.

**Choix technique :** parmi les deux options du sujet (« LLM ou NLP + classification »), nous avons choisi **NLP + classification** : le texte est transformé en nombres (TF-IDF), puis un classifieur (régression logistique) apprend à reconnaître les catégories. C'est léger, rapide, gratuit à héberger et entièrement explicable.

### Pourquoi une catégorie « Spam / Hors sujet » ?

Un modèle à 5 catégories **est obligé de choisir l'une des 5**, même pour un message qui n'en est aucune. Lors des tests, des messages comme « hello », « bonjour » ou « test » étaient classés **« Urgence »**. La 6e catégorie règle ce problème : elle apprend au modèle à reconnaître ce qui n'est pas un vrai e-mail.

---

## 2. 🗂️ Les 6 catégories

| Catégorie | Emoji | Description | Exemple |
|---|---|---|---|
| **Réclamation** | 📢 | Le client exprime un mécontentement ou conteste quelque chose | « Ma commande n'est toujours pas arrivée, je veux être remboursé. » |
| **Demande d'information** | ℹ️ | Le client pose une question pour se renseigner | « Quels sont vos horaires d'ouverture le samedi ? » |
| **Demande de rendez-vous** | 📅 | Le client veut fixer, confirmer ou déplacer une rencontre | « Serait-il possible de fixer un rendez-vous jeudi matin ? » |
| **Demande administrative** | 📄 | Le client demande un document ou une formalité | « Pourriez-vous m'envoyer une attestation de scolarité ? » |
| **Urgence** | 🚨 | La situation demande une réponse immédiate (sécurité, argent, délai) | « URGENT : on a débité ma carte sans mon accord ! » |
| **Spam / Hors sujet** | 🗑️ | Message sans contenu, charabia, publicité, bavardage personnel, autre langue | « hello », « azerty », « Gagnez un iPhone, cliquez ici ! », « Mariem va au cinéma ce soir » |

---

## 3. 📊 Résultats en un coup d'œil

| Jeu de test (jamais vu pendant l'entraînement) | Taille | Bonnes réponses |
|---|---|---|
| E-mails courts, style administratif / université | 120 | **100 %** |
| E-mails longs, style commerce en ligne | 360 | **99,7 %** |
| **E-mails écrits à la main (test le plus exigeant)** | 72 | **84,7 %** |

- Le modèle a été entraîné sur **2 310 e-mails**.
- Les 72 e-mails écrits à la main sont le **vrai test** : phrases libres, différentes de celles de l'entraînement. Le modèle y fait **11 erreurs sur 72**.
- La catégorie **Spam / Hors sujet est retrouvée à 100 %** sur le test manuel (12 sur 12), et les **réclamations aussi** (12 sur 12).
- Tous les messages qui posaient problème (« hello », « bonjour », « test », « viens vite j'ai besoin de toi mon grand nounours »…) sont maintenant classés **Spam / Hors sujet**.

---

## 4. 🗃️ Les données

### 4.1 D'où viennent les données

Le projet fusionne **deux jeux de données** de nature différente, auxquels s'ajoute la catégorie spam :

| | Jeu A (partie 1) | Jeu B (partie 2) | Spam / Hors sujet |
|---|---|---|---|
| Style | E-mails **longs** (≈ 195 caractères), commerce en ligne | E-mails **courts** (≈ 69 caractères), université / administration | Mots seuls, charabia, bavardage, publicités, anglais, darija… |
| Origine | 20 158 e-mails (20 000 générés, 98 originaux, 60 écrits à la main) | 510 e-mails écrits à la main | Générés par le script `0_ajouter_categorie_spam.py`, plus 12 écrits à la main pour le test |

**Pourquoi la fusion ?** Chaque modèle ne savait traiter que son propre style. Mesures faites **avant l'ajout du spam** (5 catégories) :

| Modèle | Test jeu B (courts) | Test 60 e-mails à la main | Test jeu A (longs) |
|---|---|---|---|
| Entraîné sur le jeu B seul | 99 % | 56,7 % | 63,3 % |
| Entraîné sur le jeu A seul (14 067 e-mails) | 70 % | 80 % | 100 % |
| **Fusion A + B** | **100 %** | **85 %** | **99,7 %** |

Chaque modèle seul s'effondre dès qu'on lui présente le style de l'autre. La fusion couvre les deux.

### 4.2 Le jeu d'entraînement final (2 310 e-mails)

- **410 e-mails** du jeu B ;
- **1 500 e-mails** du jeu A, soit **300 par catégorie**, tirés au hasard ;
- **400 exemples de spam / hors sujet**.

> **Pourquoi seulement 300 par catégorie du jeu A ?** Avec les 14 067 e-mails, ceux du jeu B (410) auraient été noyés et le modèle aurait oublié leur style.

| Catégorie | E-mails d'entraînement |
|---|---|
| Demande administrative | 385 |
| Demande d'information | 380 |
| Demande de rendez-vous | 380 |
| Réclamation | 380 |
| Urgence | 385 |
| Spam / Hors sujet | 400 |
| **Total** | **2 310** |

Les classes sont **équilibrées** : aucune n'est favorisée.

### 4.3 Comment sont fabriqués les exemples de spam

Le script `0_ajouter_categorie_spam.py` génère des exemples de **tout ce qui n'est pas un vrai e-mail** :

| Type | Exemples |
|---|---|
| Mots seuls et salutations | « hello », « Bonjour ! », « TEST », « ok », « coucou… » |
| Deux ou trois mots sans contenu | « bonjour à tous », « test test », « ceci est un test » |
| Charabia | « azerty », « qsdfgh », suites de lettres au hasard |
| Bavardage personnel | « Mariem va au cinéma ce soir », « Maman a préparé du couscous » |
| Anglais | « hello how are you doing today », « i love pizza » |
| Darija / arabizi | « 3aslema », « labes alik », « sbah el khir » |
| Publicités et arnaques | « FÉLICITATIONS ! vous avez gagné un iPhone, cliquez ici » |
| Symboles et chiffres | « 12345 », « ??? », « 😀😀😀 » |

Le script peut être relancé à tout moment : il supprime d'abord les anciens exemples de spam et les régénère.

### 4.4 Les trois jeux de test

| Jeu de test | Taille | Contenu |
|---|---|---|
| `test_ami` | 120 | E-mails courts, style administratif (20 par catégorie, spam compris) |
| `test_synth` | 360 | E-mails longs, style commerce, plus 60 exemples de spam |
| `test_manuel` | 72 | **12 e-mails par catégorie, écrits à la main : le test final** |

Les 12 messages de spam du test manuel comprennent ceux que l'auteur a lui-même essayés (« viens vite j'ai besoin de toi mon grand nounours », « mariem test test mawselha chay »…).

### 4.5 Garantie anti-triche

L'étape 1 (`1_verifier_donnees.py`) vérifie qu'**aucun e-mail de test ne se trouve dans l'entraînement**. Résultat : **0 doublon, 0 e-mail vide, 0 e-mail en commun**. Dans le script de génération du spam, les exemples de test sont aussi retirés avant de construire l'entraînement.

Le fichier final est `data/emails_fusion.csv` (2 862 e-mails), avec 4 colonnes :

| Colonne | Contenu |
|---|---|
| `email_text` | le texte de l'e-mail |
| `category` | la vraie catégorie |
| `source` | la provenance |
| `split` | `train`, `test_ami`, `test_synth` ou `test_manuel` |

---

## 5. 🧠 La méthode

Un ordinateur ne comprend pas le texte : il faut le **transformer en nombres**, puis lui apprendre à associer ces nombres à des catégories. Chaque e-mail passe ensuite par **trois filtres** (fichier `classification.py`).

```
 E-mail (texte)
      │
      ▼
 ┌──────────────────────────────────────────┐
 │ FILTRE 1 : règle « trop court »          │──► moins de 3 mots, ou aucune lettre
 └──────────────────────────────────────────┘    → Spam / Hors sujet (100 %)
      │ sinon
      ▼
 ┌──────────────────────────────────────────┐
 │ FILTRE 2 : le modèle                     │
 │  TF-IDF mots (1-2) + TF-IDF lettres (2-5)│
 │  → Régression logistique                 │──► une probabilité par catégorie (6)
 └──────────────────────────────────────────┘
      │
      ▼
 ┌──────────────────────────────────────────┐
 │ FILTRE 3 : règle « pas sûr du tout »     │──► confiance < 30 %
 └──────────────────────────────────────────┘    → Spam / Hors sujet
      │ sinon
      ▼
 Catégorie la plus probable + % de confiance
 (avertissement si la confiance est < 40 %)
```

### 5.1 TF-IDF sur les mots

*TF-IDF* donne un poids à chaque mot :

- **TF** (fréquence) : plus un mot apparaît dans l'e-mail, plus il compte ;
- **IDF** (rareté) : un mot présent dans tous les e-mails (« bonjour », « merci ») compte peu ; un mot rare et révélateur (« remboursement », « attestation ») compte beaucoup.

On regarde les mots seuls **et les paires de mots** (`ngram_range=(1, 2)`) : « rendez-vous » en dit plus que chaque mot séparé. L'option `sublinear_tf=True` évite qu'un mot répété 10 fois pèse 10 fois plus.

### 5.2 TF-IDF sur les groupes de lettres

On découpe aussi le texte en morceaux de 2 à 5 lettres (`analyzer="char_wb"`). « remboursement » et « remboursé » partagent « rembour ». Ce second regard rend le modèle **robuste aux fautes, aux variantes et aux conjugaisons**. Sur les 5 catégories, c'est ce qui a fait passer le test manuel de **78 % à 85 %**.

### 5.3 La régression logistique

C'est le classifieur. Il apprend, pour chaque catégorie, quels mots poussent vers elle ou contre elle, puis donne **une probabilité pour chacune des 6 catégories** (total = 100 %). On retient la plus haute : c'est le « pourcentage de confiance ». Réglages : `C=10` et `max_iter=2000`.

### 5.4 Les deux règles de sécurité

| Règle | Déclencheur | Pourquoi |
|---|---|---|
| **Trop court** | Moins de **3 mots** (`MIN_MOTS`) | Un mot seul (« hello ») ne peut pas être un vrai e-mail. Cette règle est **sûre à 100 %** : elle ne dépend pas du modèle. |
| **Pas sûr du tout** | Confiance **< 30 %** (`SEUIL_HORS_SUJET`) | Quand le modèle hésite entre toutes les catégories, c'est qu'aucune ne convient. |

**Comment le seuil de 30 % a été choisi :** sur les 460 e-mails légitimes de test, un seuil de 30 % n'en envoie que **1** en spam, contre 5 à 35 % et 7 à 40 %. Plus le seuil monte, plus on attrape de messages douteux, mais plus on écarte à tort de vrais e-mails. 30 % est un compromis. Il est réglable dans `config.py`.

### 5.5 Pourquoi pas un LLM ?

Un LLM serait probablement plus précis sur les phrases libres, mais il est plus lourd, plus lent, souvent payant et plus difficile à héberger gratuitement. Notre approche est **instantanée, gratuite et explicable**. Elle reste améliorable (section 15).

---

## 6. 🪜 Les étapes du projet

Chaque étape a **son propre fichier**, à lancer dans l'ordre.

| # | Fichier | Ce qu'il fait | Pourquoi c'est nécessaire |
|---|---|---|---|
| 0 | `0_ajouter_categorie_spam.py` | Génère les exemples de la catégorie « Spam / Hors sujet » et les ajoute au fichier de données | Le modèle doit apprendre ce qui n'est pas un vrai e-mail |
| 1 | `1_verifier_donnees.py` | Compte les e-mails, cherche doublons et lignes vides, vérifie qu'aucun test n'est dans l'entraînement | Données sales ou truquées = résultats faux |
| 2 | `2_entrainer_modele.py` | Le modèle apprend sur les 2 310 e-mails et est sauvegardé dans `modele/` | C'est le « cerveau » du projet |
| 3 | `3_evaluer_modele.py` | Calcule la note sur les trois jeux de test (règles de sécurité comprises) | Mesurer honnêtement la qualité |
| 4 | `4_analyser_erreurs.py` | Produit le tableau, le graphique de la matrice et la liste des e-mails mal classés | Comprendre **où** et **pourquoi** le modèle se trompe |
| 5 | `5_tester_email.py` | Teste un e-mail dans le terminal | Vérification rapide, sans le site |
| 6 | `6_tester_application.py` | Lance 27 tests automatiques : pages, API, règles, qualité du modèle | Vérifier que le site marche et que rien n'est cassé |
| 7 | `app.py` | Lance le site web | Rendre le modèle utilisable par tous |

`classification.py` n'est pas une étape : c'est la logique commune (règles + modèle), utilisée par les étapes 3, 4, 5 et par le site, pour que **le terminal, le site et l'évaluation donnent toujours la même réponse**.

---

## 7. 📈 Résultats détaillés

### 7.1 Rapport par catégorie (test des 72 e-mails à la main)

| Catégorie | Précision | Rappel | F1 | E-mails |
|---|---|---|---|---|
| Demande administrative | 1,00 | 0,92 | 0,96 | 12 |
| Demande d'information | 0,73 | 0,67 | 0,70 | 12 |
| Demande de rendez-vous | 0,89 | 0,67 | 0,76 | 12 |
| Réclamation | 0,86 | 1,00 | 0,92 | 12 |
| Spam / Hors sujet | 0,86 | 1,00 | 0,92 | 12 |
| Urgence | 0,77 | 0,83 | 0,80 | 12 |
| **Moyenne** | **0,85** | **0,85** | **0,84** | **72** |

**Comment lire ces colonnes :**

- **Précision** : quand le modèle annonce « Spam », a-t-il raison ? (1,00 = jamais de fausse alerte)
- **Rappel** : sur tous les vrais spams, combien le modèle en retrouve-t-il ? (1,00 = aucun oublié)
- **F1** : la moyenne équilibrée des deux. Plus c'est proche de 1, mieux c'est.

**Ce qu'on en retient :**

- 🗑️ **Spam / Hors sujet** : rappel de 1,00, aucun spam ne passe pour un vrai e-mail. Sa précision de 0,86 vient de 2 vrais e-mails envoyés à tort en spam (section 9).
- 📢 **Réclamation** : rappel de 1,00, aucune réclamation ratée.
- 📄 **Demande administrative** : précision de 1,00, jamais de fausse alerte.
- ℹ️ 📅 **Information et rendez-vous** : les deux plus difficiles (rappel de 0,67).

### 7.2 Une marge d'erreur à garder en tête

Avec seulement 72 e-mails, la note de 84,7 % est précise à environ **± 8 points** (intervalle de confiance à 95 %). Le vrai niveau se situe donc probablement entre **77 % et 93 %**. Plus on écrit d'e-mails à la main, plus la mesure devient fiable.

---

## 8. 🔥 La matrice de confusion

![Matrice de confusion](static/matrice_confusion.png)

### 8.1 Pourquoi une matrice ?

Un pourcentage seul (« 84,7 % ») dit que le modèle se trompe, mais **ne dit pas où**. La matrice répond à la vraie question : **quelles catégories sont confondues entre elles ?** C'est un outil de diagnostic : elle indique quelles données ajouter pour progresser.

### 8.2 Pourquoi un graphique ?

Un tableau de 36 nombres est difficile à lire. En colorant les cases (foncé = beaucoup, clair = peu), on repère en une seconde où sont les bonnes réponses et où sont les confusions. C'est aussi le meilleur support pour **présenter le projet à l'oral**.

### 8.3 Comment la lire

- **Chaque ligne** = la **vraie** catégorie de l'e-mail.
- **Chaque colonne** = la catégorie que le **modèle a répondue** (règles de sécurité comprises).
- **La diagonale** (de haut gauche à bas droite, en foncé) = les **bonnes réponses**.
- **Toute case hors diagonale** = une **erreur** : la ligne dit ce que c'était, la colonne dit ce que le modèle a cru.

### 8.4 Les nombres

| Vraie catégorie ↓ / Réponse → | Administrative | Information | Rendez-vous | Réclamation | Spam | Urgence |
|---|---|---|---|---|---|---|
| **Demande administrative** | **11** | 1 | 0 | 0 | 0 | 0 |
| **Demande d'information** | 0 | **8** | 1 | 1 | 1 | 1 |
| **Demande de rendez-vous** | 0 | 2 | **8** | 0 | 0 | 2 |
| **Réclamation** | 0 | 0 | 0 | **12** | 0 | 0 |
| **Spam / Hors sujet** | 0 | 0 | 0 | 0 | **12** | 0 |
| **Urgence** | 0 | 0 | 0 | 1 | 1 | **10** |

Bonnes réponses : 11 + 8 + 8 + 12 + 12 + 10 = **61 sur 72 = 84,7 %**.

### 8.5 Ce que la matrice nous apprend

1. **Les lignes « Réclamation » et « Spam » sont parfaites** (12/12) : leur vocabulaire est très reconnaissable.
2. **Les rendez-vous posent problème** : 2 sont pris pour de l'information, 2 pour de l'urgence.
3. **L'information est confondue avec toutes les autres catégories** : c'est la catégorie la plus « floue ».
4. **La colonne « Spam » contient 2 erreurs** : 2 vrais e-mails (1 information, 1 urgence) ont été écartés à tort. C'est le prix à payer de la règle de sécurité : mieux vaut qu'un humain revoie un message écarté que de laisser passer des spams dans les catégories.

---

## 9. 🔎 Analyse des erreurs

Les 11 e-mails mal classés sur les 72 e-mails écrits à la main :

| # | E-mail | Vrai | Réponse du modèle |
|---|---|---|---|
| 1 | « …le technicien doit passer pour la machine à laver, quel jour sera-t-il chez moi ? Je dois organiser mon absence au travail. » | Rendez-vous | Urgence |
| 2 | « Est-ce que quelqu'un peut passer chez moi pour mesurer la fenêtre avant la commande des volets ? Je suis là le samedi. » | Rendez-vous | Urgence |
| 3 | « …est-il envisageable de fixer une visio demain à 18h avec quelqu'un de l'équipe commerciale ? » | Rendez-vous | Information |
| 4 | « …Combien de temps faut-il compter pour recevoir un article commandé aujourd'hui en Belgique ? » | Information | Urgence |
| 5 | « …le colis du cadeau d'anniversaire de ma fille est introuvable, la fête est dans 3 heures ! » | Urgence | Spam |
| 6 | « …j'aimerais passer en boutique pour essayer le vélo avant de l'acheter. Quand pourrait-on se voir cette semaine ? » | Rendez-vous | Information |
| 7 | « Mon mari est parti à l'hôpital après avoir inhalé des vapeurs du produit d'entretien acheté chez vous… » | Urgence | Réclamation |
| 8 | « Est-ce que vous reprenez l'ancien matelas lors de la livraison du nouveau ? » | Information | Réclamation |
| 9 | « Où trouver les conditions générales de vente applicables à ma commande de septembre ? » | Administrative | Information |
| 10 | « …vendez-vous aussi des housses pour la tablette que vous proposez en promotion en ce moment ? » | Information | Rendez-vous |
| 11 | « Avez-vous une version de ce livre en gros caractères ? » | Information | Spam |

**Pourquoi le modèle se trompe-t-il ?**

- **Mots piégeux** : « aujourd'hui », « demain », « organiser » ou « absence » poussent vers l'urgence alors que l'e-mail est calme (erreurs 1, 2, 4).
- **Le rendez-vous sans le mot « rendez-vous »** : « passer en boutique », « se voir », « visio » (erreurs 3, 6).
- **Urgence exprimée sans mot d'urgence** : l'e-mail 7 décrit un danger réel sans employer « urgent ».
- **Frontières floues** : certaines phrases sont ambiguës même pour un humain (8, 9, 10).
- **Les deux écartés à tort (5 et 11)** : dans le cas 5, le modèle hésitait (29,4 % pour Urgence, juste sous le seuil de 30 %), et sa meilleure hypothèse était la bonne. Le cas 11 est une phrase très courte et atypique, jugée proche d'un message sans contenu par le modèle.

Ces erreurs sont **compréhensibles** : le modèle compte des mots, il ne comprend pas le sens. Des embeddings ou un LLM les corrigeraient en grande partie (section 15).

---

## 10. 🌐 Le site web

### 10.1 Fonctionnalités

- **Zone de saisie** avec compteur de caractères (5 000 maximum) et bouton « Effacer » ;
- **Exemples cliquables**, dont un message hors sujet (« hello ») et une publicité ;
- **Résultat coloré** : une couleur et un emoji par catégorie (gris pour le spam) ;
- **Jauge de confiance** animée ;
- **Explication** quand un message est écarté : « Moins de 3 mots… » ou « Aucune catégorie n'atteint 30 %… » ;
- **Avertissement** si la confiance est inférieure à **40 %** ;
- **Probabilités des 6 catégories** en barres animées ;
- **Page « Évaluation du modèle »** avec les notes et la matrice ;
- **Page « Analyse en lot »** : import d'un fichier ou texte collé, tableau de bord chiffré, tri par bloc, export CSV (voir §10.5) ;
- **Adapté aux téléphones** (design responsive).

### 10.2 Les pages

| Adresse | Contenu |
|---|---|
| `/` | Analyser un e-mail |
| `/lot` | Analyse en lot : importer une boîte mail entière |
| `/evaluation` | Notes du modèle et matrice de confusion |
| `/exemple.csv` | Fichier de 42 e-mails pour essayer l'analyse en lot |
| `/sante` | Réponse minimale `{"statut": "ok"}`, utilisée pour garder le site éveillé (§13.4) |

### 10.3 L'API

**Requête**
```http
POST /api/classer
Content-Type: application/json

{ "email": "hello" }
```

**Réponse**
```json
{
  "categorie": "Spam / Hors sujet",
  "confiance": 100.0,
  "incertain": false,
  "raison": "Moins de 3 mots : pas assez de contenu pour être un vrai e-mail.",
  "probabilites": {
    "Demande administrative": 0.0,
    "Demande d'information": 0.0,
    "Demande de rendez-vous": 0.0,
    "Réclamation": 0.0,
    "Spam / Hors sujet": 100.0,
    "Urgence": 0.0
  }
}
```

Si l'e-mail est vide ou dépasse 5 000 caractères, le serveur répond avec un code **400** et un message clair.

### 10.4 Exemples de comportement

| Message saisi | Résultat |
|---|---|
| `hello`, `bonjour`, `test`, `???`, message vide | Spam / Hors sujet (règle « trop court ») |
| `viens vite j'ai besoin de toi mon grand nounours` | Spam / Hors sujet (89 %) |
| `asdfgh jklm qwerty` | Spam / Hors sujet (98 %) |
| `Félicitations, vous avez gagné 5000 euros, cliquez ici` | Spam / Hors sujet (97 %) |
| `Je voudrais prendre rendez-vous mardi prochain.` | Demande de rendez-vous (99 %) |
| `URGENT : mon compte est bloqué, aidez-moi tout de suite !` | Urgence (98 %) |

### 10.5 Analyse en lot : comment une entreprise l'utilise

Un service client ou une administration reçoit des **centaines d'e-mails par jour**. Les trier à la main prend du temps, et un message urgent peut rester perdu au milieu des autres. La page `/lot` traite une boîte mail entière en quelques secondes.

| Ce que ça apporte | Comment |
|---|---|
| **Gain de temps** | Des centaines d'e-mails sont classés en quelques secondes |
| **Sécurité** | Les urgences sont toujours en tête de liste et ne se perdent plus |
| **Pilotage** | Nombre et pourcentage d'e-mails par catégorie : on voit la part de réclamations, de rendez-vous, de demandes administratives… et on peut répartir le travail entre les équipes |
| **Qualité** | Les messages où le modèle hésite (confiance sous 40 %) sont signalés « à vérifier » : l'humain garde la main |
| **Intégration** | Export CSV (ouvrable dans Excel) du lot entier ou d'un seul bloc : une équipe par catégorie |

**Utilisation :**

1. Exporter ou copier les e-mails dans un fichier `.csv`, `.xlsx` ou `.txt` (la plupart des messageries et outils de support savent exporter en CSV), ou les coller dans la zone de texte, un par ligne.
2. Importer le fichier (clic ou glisser-déposer) et cliquer sur **Analyser le lot**.
3. Lire le tableau de bord : **4 chiffres clés** (e-mails analysés, urgences, à vérifier, confiance moyenne), puis la **répartition** par catégorie avec nombres et pourcentages.
4. Cliquer sur une catégorie pour afficher **ce bloc seul** (tri en bloc) ; cliquer sur un message pour le lire en entier.
5. Télécharger le résultat : **tout** ou **le bloc affiché**.

**Lecture du fichier (module `lot.py`) :**

- la colonne contenant le texte est trouvée automatiquement (`message`, `email`, `texte`, `contenu`, `body`… ; sinon, la colonne de texte la plus longue) ;
- le séparateur du CSV (virgule ou point-virgule) et l'encodage (UTF-8 ou Windows) sont détectés ;
- les lignes vides sont ignorées.

**Limites volontaires :** 500 e-mails par analyse, 2 Mo par fichier, 5 000 caractères par e-mail. Aucun e-mail n'est enregistré sur le serveur : ils sont analysés puis oubliés.

**API :**
```http
POST /api/lot            (formulaire : "fichier" OU "texte")
```
```json
{
  "total": 42,
  "tronque": false,
  "a_verifier": 1,
  "confiance_moyenne": 87.8,
  "resume": { "Urgence": { "nombre": 6, "pourcentage": 14.3 }, "...": "..." },
  "lignes": [ { "n": 27, "email": "URGENT : mon compte est bloqué…", "categorie": "Urgence",
                "confiance": 98.0, "a_verifier": false, "raison": "" } ]
}
```
Les lignes sont déjà triées : urgences d'abord, puis réclamations, demandes administratives, rendez-vous, informations, et spam en dernier.

**Essai sur le fichier d'exemple (42 e-mails)** avec le modèle de ce dossier : 6 urgences, 7 réclamations, 6 demandes administratives, 6 rendez-vous, 6 demandes d'information et 11 messages hors sujet. Le fichier a été écrit avec 7 demandes d'information et 10 messages hors sujet : les comptes diffèrent donc d'un seul e-mail, une demande d'information écartée comme hors sujet. Sur le lot, 1 message est signalé « à vérifier » et la confiance moyenne est de 87,8 %. Ces chiffres peuvent varier légèrement selon la version de scikit-learn.

### 10.6 Aller plus loin : se connecter directement à la messagerie

Pour l'instant, l'entreprise **importe un fichier**. Deux évolutions permettraient de se brancher directement sur les boîtes mail :

| Piste | Principe | Contraintes |
|---|---|---|
| **Connexion directe** à Gmail (API Gmail) ou Outlook (Microsoft Graph) | L'utilisateur autorise l'accès (OAuth), l'application lit les nouveaux e-mails, les classe puis pose un libellé (Gmail) ou déplace dans un dossier (Outlook) | Créer une application chez Google ou Microsoft ; validation par Google pour un usage public ; protection des données (RGPD) |
| **Automatisation** via Zapier, Make ou Power Automate | L'outil envoie chaque nouvel e-mail à notre API `/api/classer` et applique le libellé reçu | Presque rien à coder ; l'entreprise garde le contrôle de ses e-mails |

**Avant un usage réel**, il faudrait aussi ajouter une identification des utilisateurs (le site est aujourd'hui public : toute personne qui a le lien peut l'utiliser), un hébergement privé et l'accord de l'entreprise sur le traitement des e-mails.

---

## 11. 🗁 Structure du projet

```
email_classifier_fusion/
│
├── config.py                    Réglages : chemins, catégories, couleurs, seuils, ton nom
├── classification.py            La logique : règles de sécurité + modèle (un e-mail ou un lot)
├── lot.py                       Analyse en lot : lecture du fichier + rapport chiffré
│
├── 0_ajouter_categorie_spam.py  Étape 0 : ajouter la catégorie spam aux données
├── 1_verifier_donnees.py        Étape 1 : vérifier les données
├── 2_entrainer_modele.py        Étape 2 : entraîner et sauvegarder
├── 3_evaluer_modele.py          Étape 3 : noter le modèle
├── 4_analyser_erreurs.py        Étape 4 : matrice + erreurs
├── 5_tester_email.py            Étape 5 : test dans le terminal
├── 6_tester_application.py      Étape 6 : 27 tests automatiques de l'application
│
├── app.py                       Le site web (Flask)
├── templates/
│   ├── base.html                Structure commune (en-tête, pied de page)
│   ├── index.html               Page d'analyse d'un e-mail
│   ├── lot.html                 Page d'analyse en lot
│   └── evaluation.html          Page des résultats
├── static/
│   ├── style.css                Le design (couleurs modifiables en haut)
│   ├── script.js                Le comportement de la page d'analyse
│   ├── lot.js                   Le comportement de la page en lot (tableau de bord, export)
│   └── matrice_confusion.png    Le graphique (créé par l'étape 4)
│
├── data/
│   ├── emails_fusion.csv        Les 2 862 e-mails (train + 3 tests)
│   └── exemple_boite_mail.csv   42 e-mails pour essayer l'analyse en lot
├── modele/
│   ├── email_classifier.pkl     Le modèle entraîné (créé par l'étape 2)
│   └── scores.json              Les notes (créé par l'étape 3)
│
├── requirements.txt             Les bibliothèques Python nécessaires
├── Procfile                     Commande de démarrage en ligne
├── render.yaml                  Configuration du déploiement sur Render
├── .gitignore                   Fichiers à ne pas envoyer sur GitHub
└── README.md                    Ce fichier
```

---

## 12. 💻 Installation et lancement (VS Code)

### 12.1 Prérequis

- **Python 3.10 ou plus** (vérifier avec `python --version`) ;
- **VS Code** avec l'extension Python ;
- un terminal ouvert dans le dossier du projet (`Terminal > Nouveau terminal`).

### 12.2 Environnement virtuel (recommandé)

**Windows**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 12.3 Installer les bibliothèques

```bash
pip install -r requirements.txt
```

### 12.4 Lancer les étapes dans l'ordre

```bash
python 0_ajouter_categorie_spam.py   # (déjà fait dans le fichier fourni, relançable sans risque)
python 1_verifier_donnees.py         # données propres ?
python 2_entrainer_modele.py         # crée modele/email_classifier.pkl
python 3_evaluer_modele.py           # affiche les notes
python 4_analyser_erreurs.py         # crée le graphique et liste les erreurs
python 5_tester_email.py             # (optionnel) test dans le terminal
python 6_tester_application.py       # 27 tests automatiques du site et du modèle
```

### 12.5 Lancer le site

```bash
python app.py
```

Puis ouvrir **http://127.0.0.1:5000** dans le navigateur. Ce lien ne fonctionne que sur ton ordinateur : pour un lien public, voir la section suivante.

### 12.6 Problèmes fréquents

| Problème | Solution |
|---|---|
| `ModuleNotFoundError` | Lancer `pip install -r requirements.txt` (avec l'environnement virtuel activé) |
| `FileNotFoundError: email_classifier.pkl` | Lancer d'abord `python 2_entrainer_modele.py` |
| La page Évaluation est vide | Lancer `3_evaluer_modele.py` et `4_analyser_erreurs.py` |
| Avertissement de version scikit-learn | Ré-entraîner avec `2_entrainer_modele.py` sur ta machine |
| Le site affiche encore l'ancien design | Faire `Ctrl+F5` dans le navigateur |

---

## 13. 🚀 Mise en ligne

Le but est d'obtenir un **lien public** que n'importe qui peut ouvrir. Le projet est prêt pour **Render** (gratuit).

### 13.1 Étape A : envoyer le projet sur GitHub

1. Créer un compte sur github.com.
2. Créer un nouveau dépôt (*New repository*), par exemple `classification-emails`.
3. Envoyer tout le contenu du dossier du projet (glisser-déposer sur la page du dépôt, ou via Git).

### 13.2 Étape B : déployer sur Render

1. Créer un compte sur **render.com** et le connecter à GitHub.
2. Cliquer sur **New > Blueprint**, puis choisir le dépôt. Render lit `render.yaml` et configure tout seul.
   *(Alternative : **New > Web Service**, avec `pip install -r requirements.txt && python 2_entrainer_modele.py && python 3_evaluer_modele.py && python 4_analyser_erreurs.py` comme commande de build et `gunicorn app:app` comme commande de démarrage.)*
3. Attendre quelques minutes que le déploiement se termine.
4. Récupérer le lien public du type **`https://nom-du-projet.onrender.com`**.

Le modèle est **ré-entraîné automatiquement pendant le déploiement** : il est donc toujours compatible avec la version de scikit-learn installée en ligne.

### 13.3 À savoir

- Sur l'offre gratuite, le site **s'endort après une période d'inactivité** : la première ouverture peut prendre une trentaine de secondes à une minute. C'est normal.
- Chaque modification envoyée sur GitHub redéploie le site automatiquement.
- Autre option gratuite : **Hugging Face Spaces**, qui nécessite un `Dockerfile`.
- Pour supprimer l'attente d'une minute, voir la section suivante.

### 13.4 Éviter l'attente d'une minute à l'ouverture

**Cause :** sur l'offre gratuite, Render **endort le site après environ 15 minutes sans visite**. À la visite suivante, il doit redémarrer (lancer Python, charger le modèle) : cela prend environ une minute.

**Solution gratuite :** un service de surveillance visite le site toutes les 5 minutes, donc il ne s'endort jamais. Le projet contient pour cela une page minimale, `/sante`, qui répond juste `{"statut": "ok"}` sans rien calculer.

Avec **UptimeRobot** (uptimerobot.com) :

1. Créer un compte gratuit.
2. Cliquer sur **Add New Monitor**.
3. *Monitor Type* : **HTTP(s)**.
4. *URL* : `https://classification-emails.onrender.com/sante` (remplacer par ton adresse).
5. *Monitoring Interval* : **5 minutes** (si l'offre gratuite en propose un plus long, choisir 14 minutes au maximum).
6. Enregistrer.

Alternative équivalente : **cron-job.org** (créer une tâche qui ouvre la même adresse toutes les 10 minutes).

**Vérifier :** ne pas ouvrir le site pendant 30 minutes, puis l'ouvrir. Il doit s'afficher tout de suite.

**À savoir :**

- L'offre gratuite de Render comprend un nombre d'heures par mois (environ 750) : suffisant pour **un** site allumé en permanence, pas pour deux. Les conditions peuvent changer : vérifier la page des tarifs de Render.
- Le premier chargement juste après un déploiement reste lent, c'est normal.
- La solution sûre est une **offre payante** de Render, qui n'endort jamais le site.
- Avant une présentation, ouvrir le site 5 minutes à l'avance reste une bonne précaution.

---

## 14. 🎨 Personnaliser le site

| Je veux changer… | Où |
|---|---|
| Le nom du projet, le sous-titre, **mon nom** | `config.py` (`NOM_PROJET`, `SOUS_TITRE`, `AUTEUR`) |
| Les emojis et couleurs des catégories | `config.py` (`CATEGORIES`) |
| Les couleurs générales, le fond | `static/style.css` (bloc `:root` en haut) |
| Le seuil d'avertissement (40 %) | `config.py` (`SEUIL_CONFIANCE`) |
| Le seuil « hors sujet » (30 %) et le nombre minimal de mots (3) | `config.py` (`SEUIL_HORS_SUJET`, `MIN_MOTS`) |
| Les e-mails d'exemple | `templates/index.html` (liste `EXEMPLES`) |
| Le nombre maximal d'e-mails en lot, la taille du fichier, l'ordre des catégories | `config.py` (`MAX_EMAILS_LOT`, `MAX_TAILLE_FICHIER_MO`, `PRIORITE`) |
| Les exemples de spam utilisés pour l'apprentissage | `0_ajouter_categorie_spam.py`, puis relancer les étapes 0 à 4 |

Exemple pour passer à un thème clair : dans `style.css`, remplacer `--fond: #0F1424` par `#F4F7FC`, `--carte` par `#FFFFFF`, `--texte` par `#142B52` et `--bordure` par `#DCE6F2`.

---

## 15. 🔭 Limites et améliorations possibles

### 15.1 Limites actuelles

- **Le modèle compte des mots, il ne comprend pas le sens** : « demain » ou « aujourd'hui » peuvent le faire pencher vers « Urgence » à tort. Il ne comprend pas non plus la négation : « ce n'est pas urgent » contient le mot « urgent ».
- **Les exemples de spam sont fabriqués par un script**, pas collectés dans de vrais courriers indésirables. Le modèle reconnaît très bien ceux qui leur ressemblent, mais un spam d'un style totalement nouveau peut lui échapper.
- **Les données sont en partie synthétiques** : beaucoup d'e-mails suivent des modèles de phrases, plus réguliers que de vrais e-mails.
- **Seulement 72 e-mails écrits à la main** : la mesure de 84,7 % est donc approximative (± 8 points).
- **La règle de sécurité peut écarter à tort** un vrai e-mail très court ou atypique (2 cas sur 72 dans le test).
- **Une seule catégorie par e-mail** : un message peut en réalité contenir une réclamation et une demande de rendez-vous.
- **Français uniquement** : les autres langues sont écartées comme hors sujet.
- **Pas de lecture des pièces jointes**, ni du sujet de l'e-mail, ni des signatures.

### 15.2 Améliorations possibles

| Idée | Effet attendu |
|---|---|
| **Embeddings multilingues** (`paraphrase-multilingual-MiniLM-L12-v2`) à la place de TF-IDF | Comprend le sens des phrases : corrige la plupart des erreurs de la section 9 |
| **Ajouter de vrais spams** (jeux de données publics) et de vrais e-mails | Meilleure reconnaissance des styles inattendus |
| **Écrire 10 à 15 e-mails à la main par catégorie** et les ajouter à l'entraînement | Le modèle voit plus de vraies formulations |
| **Agrandir le test manuel** (par exemple 150 e-mails) | Mesure plus fiable |
| **Fine-tuning de CamemBERT** (modèle français) | Meilleure précision possible, mais plus lourd |
| **Connexion directe à Gmail / Outlook** (§10.6) ou automatisation via Zapier, Make, Power Automate | Plus besoin d'importer un fichier : le tri se fait tout seul à l'arrivée des e-mails |
| **Identification des utilisateurs** et hébergement privé | Condition indispensable avant d'analyser de vrais e-mails d'entreprise |
| **Bouton « corriger la catégorie »** sur le site | Collecte de nouvelles données réelles |
| **Plusieurs étiquettes par e-mail** | Gère les messages mixtes |

---

## 16. 📖 Glossaire

| Terme | Définition simple |
|---|---|
| **NLP** | *Natural Language Processing* : faire traiter du texte humain par un ordinateur |
| **Classification** | Ranger un élément dans une catégorie parmi plusieurs |
| **Spam / Hors sujet** | Tout message qui n'est pas un vrai e-mail exploitable : sans contenu, charabia, publicité, bavardage personnel |
| **Règle de sécurité** | Contrôle ajouté avant ou après le modèle (trop court, pas sûr du tout) |
| **Seuil** | Valeur limite : en dessous, on change de décision (par exemple 30 % de confiance) |
| **TF-IDF** | Donne un poids à chaque mot : important s'il est fréquent dans l'e-mail mais rare dans les autres |
| **N-gramme** | Suite de *n* mots (ou lettres) consécutifs |
| **Régression logistique** | Algorithme qui calcule une probabilité pour chaque catégorie |
| **Entraînement (train)** | Les e-mails sur lesquels le modèle apprend |
| **Test** | Des e-mails que le modèle n'a jamais vus, pour le noter honnêtement |
| **Accuracy** | Pourcentage de bonnes réponses |
| **Précision** | Parmi les e-mails que le modèle met dans une catégorie, la part qui y est vraiment |
| **Rappel** | Parmi les vrais e-mails d'une catégorie, la part que le modèle retrouve |
| **F1** | Moyenne équilibrée de la précision et du rappel |
| **Matrice de confusion** | Tableau qui croise la vraie catégorie et la réponse du modèle |
| **Fuite de données** | Quand des e-mails de test se retrouvent dans l'entraînement : la note devient fausse |
| **Overfitting (surapprentissage)** | Le modèle apprend les exemples par cœur et échoue sur du nouveau |
| **Embedding** | Représentation d'un texte par des nombres qui capturent son sens |
| **API** | Façon dont le site et le serveur s'échangent des données |
| **Déploiement** | Mettre l'application en ligne pour qu'elle soit accessible à tous |
| **Fichier `.pkl`** | Le modèle entraîné, sauvegardé sur le disque |

---

## 17. 🧰 Technologies, rôle et justification de chaque choix

Le sujet demande d'expliquer **à quoi sert chaque bibliothèque** et de **justifier pourquoi on l'a choisie plutôt qu'une autre**.

### 17.1 Intelligence artificielle

| Outil | À quoi il sert dans le projet | Pourquoi lui plutôt qu'un autre |
|---|---|---|
| **scikit-learn** | Fournit tout le cœur IA : transformation du texte, classifieur, métriques, matrice de confusion | **Alternatives écartées : TensorFlow, PyTorch, Transformers, LangChain.** Ils sont faits pour de gros modèles (téléchargements de centaines de Mo, mémoire importante, souvent un GPU). Avec 2 310 e-mails courts, ils seraient trop lourds, plus lents, difficiles à héberger gratuitement et peu explicables. scikit-learn entraîne le modèle en quelques secondes. |
| **TfidfVectorizer** (mots et lettres) | Transforme chaque e-mail en nombres : poids de chaque mot (rare et révélateur = important) et de chaque morceau de lettres | **Alternative : CountVectorizer** (simple comptage) donne autant de poids à « bonjour » qu'à « remboursement ». **Alternative : embeddings** (comprennent le sens) plus précis mais nécessitent un modèle de plusieurs centaines de Mo (voir [§15](#15--limites-et-améliorations-possibles)). |
| **LogisticRegression** | Apprend quels mots mènent à quelle catégorie et donne **une probabilité par catégorie** | **SVM** : pas de probabilités natives, or on en a besoin pour la confiance. **Naive Bayes** : plus rapide mais moins précis quand les mots sont corrélés (cas des paires de mots). **Random Forest** : lent et peu adapté aux milliers de colonnes creuses du texte. **Réseau de neurones** : disproportionné pour ce volume de données. |
| **Règles de sécurité** (`classification.py`) | Écartent les messages trop courts ou sur lesquels le modèle hésite | Un modèle seul est obligé de répondre. Les règles sont simples, **sûres à 100 %** pour les mots seuls et expliquent leur décision à l'utilisateur. |
| **joblib** | Sauvegarde le modèle entraîné dans `email_classifier.pkl` et le recharge | **Alternative : pickle.** joblib est recommandé par scikit-learn, car plus efficace pour les gros tableaux de nombres. |

**Pourquoi pas un LLM (l'autre option du sujet) ?** Plus lourd, plus lent, souvent payant, difficile à héberger gratuitement, et ses décisions sont moins explicables. Le sujet propose « LLM **ou** NLP + classification » : nous avons choisi la seconde voie et pouvons expliquer chaque étape.

### 17.2 Données et analyse

| Outil | À quoi il sert dans le projet | Pourquoi lui plutôt qu'un autre |
|---|---|---|
| **Python** | Langage de tout le projet | Le standard de l'IA : toutes les bibliothèques de machine learning y existent. **Alternatives : R** (moins répandu pour le web), **JavaScript** (bibliothèques d'IA moins mûres). |
| **pandas** | Lit le fichier CSV, filtre par jeu (`train`, `test_manuel`…), compte et croise les catégories | **Alternatives : module `csv`** (trop bas niveau), **Excel** (non automatisable). pandas fait un filtre en une ligne. |
| **numpy** | Calcul sur les tableaux de nombres | Utilisé en interne par scikit-learn et pandas ; installé automatiquement avec eux. |
| **matplotlib** | Dessine la matrice de confusion et la sauvegarde en image | **Alternatives : seaborn, plotly.** Elles ajouteraient des dépendances pour un seul graphique. matplotlib est déjà utilisé par scikit-learn pour la matrice. |
| **openpyxl** | Permet à pandas de lire les fichiers Excel (`.xlsx`) importés dans l'analyse en lot | Seule dépendance supplémentaire pour Excel ; sans elle, l'utilisateur doit enregistrer en `.csv`. |
| **CSV** (`emails_fusion.csv`) | Stocke les 2 862 e-mails et leur catégorie | **Alternatives : SQLite, MySQL, PostgreSQL.** Une base de données sert à écrire et lire en même temps ; ici les données sont lues seulement. Un CSV est simple, lisible dans Excel, directement chargé par pandas et versionnable sur GitHub. |

### 17.3 Site web

| Outil | À quoi il sert dans le projet | Pourquoi lui plutôt qu'un autre |
|---|---|---|
| **Flask** | Serveur web : affiche les pages et répond à l'API `/api/classer` | **Streamlit** : très rapide à écrire, mais le design est très limité (c'est ce qui a motivé le changement). **FastAPI** : excellent pour de grandes API, plus complexe pour un petit site de 2 pages. **Django** : trop lourd (base de données, administration, utilisateurs) pour ce besoin. Flask est minimal et suffisant. |
| **Jinja2** (inclus dans Flask) | Remplit les pages HTML avec les données (`{{ nom_projet }}`, notes, catégories) | Fourni avec Flask : aucune installation supplémentaire. |
| **HTML + CSS + JavaScript** (sans framework) | Structure, design et comportement de la page (envoi de l'e-mail, barres animées) | **Alternatives : React, Vue.js, Bootstrap.** Ils demandent une étape de construction et des dizaines de fichiers. Pour 2 pages, du CSS avec variables de couleurs (modifiables en 7 lignes) et un `fetch` suffisent, et le design est entièrement personnalisable. |
| **Gunicorn** | Serveur de production qui fait tourner Flask en ligne | Le serveur intégré de Flask (`app.run`) est réservé au développement. Gunicorn gère plusieurs visiteurs et est le standard sur Render. |

### 17.4 Tests, hébergement et outils

| Outil | À quoi il sert dans le projet | Pourquoi lui plutôt qu'un autre |
|---|---|---|
| **unittest** | Exécute les 27 tests automatiques | Fourni avec Python : rien à installer. **Alternative : pytest**, plus confortable mais une dépendance de plus. |
| **GitHub** | Stocke le code et déclenche le déploiement | Standard ; Render s'y connecte directement. |
| **Render** | Héberge le site en ligne avec un lien public | Gratuit, lit `render.yaml`, ré-entraîne le modèle au déploiement. **Alternatives : Hugging Face Spaces** (nécessite un Dockerfile), **PythonAnywhere** (configuration plus manuelle). |
| **Visual Studio Code** | Éditeur de code | Gratuit, intégré au terminal et à Python. |

---

## 18. 🧪 Tests de l'application

Le sujet demande de **réaliser des tests pour vérifier le fonctionnement de l'application**. Il y a deux niveaux, qui ne mesurent pas la même chose :

| | Évaluation du modèle (§7) | Tests de l'application (ce §) |
|---|---|---|
| Question | Le modèle classe-t-il **bien** ? | L'application **fonctionne-t-elle** et résiste-t-elle aux cas anormaux ? |
| Résultat | Un pourcentage (≈ 85 %) | Réussi ou échoué |
| Fichier | `3_evaluer_modele.py` | `6_tester_application.py` |

### 18.1 Lancer les tests

```bash
py 6_tester_application.py
```

Aucun serveur à démarrer : le programme utilise le client de test de Flask, qui simule un navigateur.

### 18.2 Ce qui est testé (27 tests)

| Groupe | Tests | Ce qui est vérifié |
|---|---|---|
| **Pages** | 4 | `/` et `/evaluation` répondent (code 200) ; `style.css` et `script.js` sont servis ; une page inconnue donne bien une erreur 404 |
| **Erreurs de l'API** | 4 | E-mail vide, e-mail d'espaces, e-mail de plus de 5 000 caractères, requête sans contenu : le serveur répond **400** avec un message, sans planter |
| **Format de la réponse** | 1 | La réponse contient les 5 champs attendus, les **6 catégories**, et les probabilités font **100 %** au total |
| **Règle « trop court »** | 1 | `hello`, `bonjour`, `test`, `salut`, `ok`, `???`, `12345`, `😀😀😀`, `a b` sont classés **Spam / Hors sujet** avec une raison |
| **Une phrase claire par catégorie** | 1 | 5 phrases typiques tombent dans la bonne catégorie |
| **Messages réellement essayés** | 1 | Les cas qui étaient mal classés en « Urgence » avant la catégorie Spam (« viens vite j'ai besoin de toi mon grand nounours », « mariem test test mawselha chay »…) |
| **Analyse en lot** | 9 | Page et fichier d'exemple ; texte collé : total, pourcentages égaux à 100 % et 6 catégories comptées ; **urgences en premier, spam en dernier** ; CSV avec colonne `message` détectée ; colonne au nom inconnu détectée ; fichier d'exemple (42 e-mails) ; erreurs (vide, `.pdf`) ; **limite de 500 e-mails** ; **le lot donne exactement les mêmes catégories que les e-mails un par un** |
| **Page de santé** | 1 | `/sante` répond `ok` (utilisée pour garder le site éveillé) |
| **Qualité du modèle** | 5 | Notes minimales sur les 3 jeux de test (95 %, 95 %, 75 %), **aucune fuite de données** entre entraînement et test, les 6 catégories sont présentes |

### 18.3 Résultat

```
Ran 27 tests in 0.5s

OK
```

**Les 27 tests réussissent.** Les tests de qualité servent de garde-fou : si une modification dégrade le modèle sous le seuil, le test échoue et le signale avant la mise en ligne.

### 18.4 Tests manuels sur le site en ligne

En plus des tests automatiques, le site public (`onrender.com`) a été testé à la main depuis un navigateur : saisie d'un e-mail, affichage du résultat et des barres, page d'évaluation avec la matrice. C'est lors de ce test qu'une ancienne mention « 60 e-mails » restée sur la page a été repérée (voir §19).

---

## 19. 🧩 Problèmes rencontrés et solutions

Le sujet demande de présenter **les problèmes rencontrés**. Voici ceux qui sont réellement arrivés pendant le projet.

| # | Problème | Cause | Solution | Résultat |
|---|---|---|---|---|
| 1 | Un e-mail de test n'était pas classé dans la bonne catégorie | Le premier jeu de données était à 99 % synthétique (phrases générées à partir de modèles) : le modèle apprenait les modèles, pas le sens | Écriture de **60 e-mails à la main** comme test indépendant | Score honnête (80 %) à la place des 99,9 % trompeurs |
| 2 | Deux projets qui réussissaient chacun sur leurs données mais échouaient sur celles de l'autre (50 à 70 %) | Deux styles très différents : e-mails courts d'université et e-mails longs de commerce | **Fusion** des deux jeux de données, avec 300 e-mails par catégorie du plus gros pour ne pas noyer l'autre | 100 %, 99,7 % et 85 % sur les trois tests |
| 3 | « hello », « bonjour » et « test » étaient classés **Urgence** | Un modèle à 5 catégories est obligé de répondre, même pour un message sans catégorie | **6e catégorie « Spam / Hors sujet »** (400 exemples) + règle « moins de 3 mots » + règle « confiance sous 30 % » | Tous les messages essayés sont écartés ; spam retrouvé à 100 % sur le test manuel |
| 4 | Le design de Streamlit ne plaisait pas et était peu modifiable | Streamlit impose son style | Réécriture en **Flask + HTML/CSS/JavaScript** avec des couleurs modifiables | Design entièrement personnalisé |
| 5 | Le fichier d'entraînement faisait tout (apprendre, noter, dessiner, lister) | Tout dans un seul script, difficile à relire et à expliquer | **Découpage en un fichier par étape** (0 à 7) | Chaque fichier a un seul rôle |
| 6 | Sur Windows, `py app.py` plantait au démarrage (`KeyboardInterrupt`) | Le mode debug de Flask lançait le programme **deux fois**, donc chargeait le modèle deux fois (très lent avec Python 3.14) ; de plus le `.pkl` créé sur une autre machine peut être incompatible | `use_reloader=False` dans `app.py` ; **ré-entraînement du modèle sur la machine** (`py 2_entrainer_modele.py`) ; sur Render, le modèle est ré-entraîné à chaque déploiement | Démarrage fiable en local et en ligne |
| 7 | Les noms des colonnes de la matrice de confusion se chevauchaient | Figure trop petite pour 6 noms longs | Figure agrandie et libellés décalés (`ha="right"`) | Graphique lisible |
| 8 | La page d'évaluation du site affichait encore « 60 e-mails » alors que le test en contient 72 | Nombre écrit en dur dans des scripts et dans une page ; anciens fichiers restés sur GitHub | Le nombre est maintenant **calculé automatiquement** d'après les données | Plus de décalage possible |
| 9 | Des alertes CSS apparaissent dans VS Code sur `evaluation.html` | VS Code lit `width: {{ valeur }}%` comme du CSS, alors que c'est du Jinja remplacé par Flask | Sans effet sur le site ; peut être supprimé avec l'extension *Better Jinja* | Aucune erreur dans le navigateur |
| 10 | Le site en ligne met environ 1 minute à s'ouvrir | L'offre gratuite de Render endort le site après environ 15 minutes d'inactivité | Page légère `/sante` + service de surveillance gratuit qui la visite toutes les 5 minutes (§13.4) | À confirmer par le test d'ouverture après configuration de la surveillance |

### Problèmes qui restent ouverts

- **La négation n'est pas comprise** : « ce n'est pas urgent » contient le mot « urgent ». Seuls des embeddings ou un LLM le résoudraient vraiment.
- **Le site gratuit s'endort** après une période d'inactivité : atténué par la surveillance (§13.4), mais cela dépend d'un service extérieur.
- **Le site est public et sans identification** : acceptable pour une démonstration, pas pour de vrais e-mails d'entreprise (§10.6).
- **2 vrais e-mails sur 72 sont écartés à tort** comme hors sujet : contrepartie de la règle de sécurité.
- **Le test manuel est petit** (72 e-mails, marge d'erreur d'environ ± 8 points).

---

---

## 👤 Auteur

Projet réalisé par **Ton nom ici** *(à modifier)* : fusion de deux projets de classification d'e-mails, deux jeux de données et une application web.
