# Classification automatique des e-mails




**Sujet 3 :** Analyser les e-mails reçus et les classer automatiquement en cinq catégories : Réclamation, Demande d'information, Demande de rendez-vous, Demande administrative et Urgence.

**Approche utilisée :** NLP (traitement automatique du langage naturel) + Machine Learning.

---

## 1. Présentation et objectif du projet

Un service client reçoit parfois des centaines d'e-mails par jour. Leur classement manuel prend du temps et un message urgent risque de passer inaperçu.

Notre objectif est de développer une application capable de lire les e-mails en français et de les classer automatiquement selon leur contenu.

L'application permet de :

- Classer chaque e-mail dans l'une des cinq catégories du sujet.
- Détecter les messages qui ne correspondent pas à un véritable e-mail et les placer dans une sixième catégorie : Spam / Hors sujet.
- Afficher un pourcentage de confiance pour chaque prédiction.
- Analyser plusieurs e-mails simultanément grâce à l'analyse en lot.
- Afficher le nombre et le pourcentage de messages par catégorie.
- Filtrer et exporter les résultats au format CSV.

La catégorie Spam / Hors sujet a été ajoutée après avoir constaté que des messages très courts comme « hello » pouvaient être classés à tort comme des urgences.

## 2. Les catégories de classification

Le modèle distingue six catégories :

| Catégorie | Exemple |
|---|---|
| Réclamation | « Ma commande n'est toujours pas arrivée, je veux être remboursé. » |
| Demande d'information | « Quels sont vos horaires d'ouverture le samedi ? » |
| Demande de rendez-vous | « Serait-il possible de fixer un rendez-vous jeudi matin ? » |
| Demande administrative | « Pourriez-vous m'envoyer une attestation de scolarité ? » |
| Urgence | « URGENT : on a débité ma carte sans mon accord ! » |
| Spam / Hors sujet | « hello », « azerty », « Gagnez un iPhone ! » |

## 3. Dataset : sources et constitution des données

Nous avons utilisé plusieurs ensembles de données présentant des styles d'e-mails différents.

### 3.1. Les sources

**Jeu A : e-mails longs**

- 20 158 e-mails longs de type commerce en ligne.
- Répartis en 76 intentions, rattachées aux cinq catégories du sujet.
- 20 000 e-mails synthétiques.
- 98 e-mails marqués « original ».
- 60 e-mails écrits à la main pour le test.

Les 20 000 e-mails synthétiques proviennent du fichier `emails_5_classes.csv` de notre premier projet. Leur méthode de génération n'est pas documentée.

**Jeu B : e-mails courts**

- 510 e-mails de type université / administration.
- Écrits en partie à la main et en partie avec l'aide d'une IA.

**Corpus Enron**

Nous avons également utilisé le corpus Enron, version du 7 mai 2015, avec des modifications.

Source : https://www.cs.cmu.edu/~enron/

La contribution exacte du corpus Enron au fichier final doit être précisée à partir du processus de préparation des données.

### 3.2. Fichier final

Le fichier utilisé pour l'entraînement et les tests est :

`data/emails_fusion.csv`

Il contient :

- 2 862 e-mails.
- 4 colonnes : `email_text`, `category`, `source` et `split`.

Le jeu A complet n'est pas présent dans le dépôt : seul un échantillon y est fourni.

### 3.3. Répartition des données

**Entraînement : 2 310 e-mails**

| Source | Nombre d'e-mails |
|---|---:|
| Jeu A | 1 500 |
| Jeu B | 410 |
| Spam généré | 400 |
| **Total** | **2 310** |

Les 1 500 e-mails du jeu A correspondent à 300 exemples par catégorie parmi les cinq catégories initiales.

**Tests : 552 e-mails**

| Jeu de test | Nombre d'e-mails |
|---|---:|
| E-mails courts | 120 |
| E-mails longs | 360 |
| E-mails écrits à la main | 72 |
| **Total** | **552** |

Les trois jeux de test sont utilisés pour évaluer le comportement du modèle sur différents styles de messages.

## 4. Prétraitement et préparation des données

Avant l'entraînement, les données sont organisées pour permettre au modèle de les exploiter.

Les principales opérations documentées sont :

- Regroupement des jeux de données A et B.
- Association de chaque e-mail à une catégorie.
- Ajout d'exemples de Spam / Hors sujet.
- Séparation des données d'entraînement et des données de test.
- Transformation des textes en représentations numériques avec TF-IDF.

Nous utilisons deux représentations complémentaires :

- **TF-IDF sur les mots :** prend en compte les mots et les groupes de un à deux mots.
- **TF-IDF sur les caractères :** prend en compte les groupes de deux à cinq lettres afin de mieux reconnaître les fautes et les différentes formes des mots.

Les opérations détaillées de nettoyage du texte ne sont pas documentées dans cette version.

## 5. Algorithme et modèle utilisés

Notre projet utilise une méthode de traitement automatique du langage naturel (NLP) associée à un algorithme de classification.

### 5.1. TF-IDF

TF-IDF transforme les textes en valeurs numériques exploitables par le modèle.

Cette méthode donne davantage d'importance aux mots caractéristiques d'un message qu'aux mots très fréquents.

Exemple :

- « remboursement » peut être un mot révélateur d'une réclamation.
- « bonjour » est un mot courant qui apporte moins d'informations sur la catégorie.

Nous utilisons également des groupes de lettres pour rendre le modèle plus résistant aux fautes d'orthographe et aux conjugaisons.

### 5.2. Régression logistique

La régression logistique est l'algorithme utilisé pour classifier les e-mails.

Elle calcule une probabilité pour chacune des six catégories et permet de retenir la catégorie ayant le score le plus élevé.

### 5.3. Paramètres du modèle

| Composant | Paramètres |
|---|---|
| TF-IDF sur les mots | Groupes de 1 à 2 mots, `sublinear_tf` |
| TF-IDF sur les caractères | Groupes de 2 à 5 lettres, `min_df = 2` |
| Régression logistique | `C = 10`, `max_iter = 2000`, `random_state = 42` |

### 5.4. Pourquoi ce choix ?

Nous avons choisi TF-IDF et la régression logistique car cette combinaison est légère, rapide, explicable et adaptée à notre volume de données.

Elle permet également d'obtenir des probabilités utiles pour gérer les messages incertains.

## 6. Pipeline de décision

Chaque e-mail passe par trois étapes :

**Étape 1 : règle des messages trop courts**

Si le message contient moins de trois mots, il est classé directement dans Spam / Hors sujet.

**Étape 2 : classification par le modèle**

Le modèle calcule six probabilités, une pour chaque catégorie.

**Étape 3 : vérification de la confiance**

- Si la meilleure probabilité est inférieure à 30 %, le message est classé Spam / Hors sujet.
- Si elle est comprise entre 30 % et 40 %, la catégorie est conservée, mais le message est signalé « à vérifier ».
- À partir de 40 %, la catégorie est conservée sans ce signalement.

Cette organisation permet de limiter certaines classifications peu fiables.

## 7. Méthode d'entraînement

L'entraînement est réalisé avec les 2 310 e-mails prévus à cet effet.

Les principales étapes sont :

1. Charger les données d'entraînement.
2. Transformer les textes avec les deux représentations TF-IDF.
3. Entraîner la régression logistique sur les données préparées.
4. Sauvegarder le modèle pour qu'il puisse être utilisé par l'application.

Le modèle sauvegardé est ensuite chargé lors de la classification des nouveaux e-mails.

Le script principal d'entraînement est `2_entrainer_modele.py`.

## 8. Protocole de test et évaluation

Pour évaluer le modèle, nous avons utilisé trois jeux de test distincts, jamais utilisés pour son entraînement.

### 8.1. Les jeux de test

| Jeu | Taille | Description |
|---|---:|---|
| Courts | 120 | E-mails de style administratif |
| Longs | 360 | E-mails de style commerce |
| Écrits à la main | 72 | Phrases libres, 12 par catégorie |

Le test écrit à la main est particulièrement intéressant, car il permet de vérifier le comportement du modèle sur des formulations différentes de celles utilisées pendant l'entraînement.

Le script `1_verifier_donnees.py` vérifie l'absence de doublons et d'e-mails identiques entre l'entraînement et les tests.

### 8.2. Métriques d'évaluation

Nous utilisons les éléments suivants pour évaluer le modèle :

| Métrique | Rôle |
|---|---|
| Accuracy | Pourcentage de prédictions correctes |
| Matrice de confusion | Identifie les catégories correctement classées et les confusions |
| Précision (Precision) | Mesure la proportion de prédictions d'une catégorie qui sont correctes |
| Rappel (Recall) | Mesure la proportion des e-mails d'une catégorie correctement retrouvés |
| F1-score | Combine la précision et le rappel |

Les valeurs de précision, rappel et F1-score par catégorie doivent être ajoutées à partir du rapport effectivement produit par le script d'évaluation. Les résultats ci-dessous présentent les accuracies disponibles.

### 8.3. Résultats obtenus

| Jeu de test | Bonnes réponses |
|---|---:|
| E-mails courts | 100 % |
| E-mails longs | 99,7 % |
| E-mails écrits à la main | 84,7 % |

Le résultat le plus représentatif est celui du test écrit à la main :

- 72 phrases libres.
- 12 phrases par catégorie.
- 84,7 % de bonnes réponses.
- 11 erreurs.

Avec seulement 72 e-mails, cette mesure reste approximative, avec une incertitude estimée à environ ± 8 points.

Les réclamations et le spam ont été retrouvés à 100 % dans ce test.

**Remarque :** le test manuel a également servi à comparer certains réglages du modèle. Il n'est donc pas totalement indépendant.



## 9. Matrice de confusion et analyse des erreurs

### 9.1. Qu'est-ce qu'une matrice de confusion ?

La matrice de confusion est un tableau qui permet d'évaluer les prédictions du modèle en comparant les catégories réelles des e-mails avec les catégories prédites.

- Chaque ligne représente la catégorie réelle.
- Chaque colonne représente la catégorie prédite.
- La diagonale représente les bonnes prédictions.
- Les autres cases représentent les erreurs de classification.

Elle permet donc de savoir non seulement combien d'erreurs le modèle réalise, mais aussi quelles catégories sont confondues.

### 9.2. Résultats observés

L'analyse de la matrice de confusion du test écrit à la main montre que :

- Les réclamations et les messages Spam / Hors sujet sont reconnus à 100 %.
- Les demandes de rendez-vous et les demandes d'information sont les catégories les moins bien reconnues, avec 8 bonnes réponses sur 12 pour chacune.

Pour les demandes de rendez-vous :
- 2 messages sont classés comme demandes d'information.
- 2 messages sont classés comme urgences.

Les principales causes des erreurs sont :

- Certains mots comme « aujourd'hui » et « demain » peuvent orienter à tort le modèle vers la catégorie Urgence.
- Les demandes de rendez-vous peuvent être formulées sans utiliser l'expression « rendez-vous », par exemple « se voir » ou « passer en boutique ».
- Certaines phrases sont ambiguës et peuvent être difficiles à interpréter.
- Deux véritables e-mails sont écartés à tort comme Spam / Hors sujet, en raison des règles de sécurité.

### 9.3. Interprétation

La matrice de confusion montre que le modèle obtient de bons résultats sur plusieurs catégories, mais rencontre encore des difficultés pour distinguer certaines demandes d'information, de rendez-vous et d'urgence.

Ces erreurs s'expliquent notamment par les ressemblances entre les mots utilisés dans différentes catégories.

Cette analyse montre une limite importante de notre approche : le modèle analyse les mots et leurs associations, mais ne comprend pas réellement le sens global des phrases.

Une amélioration possible serait d'utiliser des embeddings ou un modèle comme CamemBERT afin de mieux prendre en compte le contexte des messages.
## . Pourquoi fusionner les deux jeux de données ?
Nous avons constaté que les modèles entraînés séparément ne fonctionnaient pas aussi bien sur les styles de messages différents.

Les résultats, mesurés sans la catégorie Spam, sont les suivants :

| Modèle | Test jeu B | Test écrit à la main | Test jeu A |
|---|---:|---:|---:|
| Entraîné sur B seul | 100 % | 61,7 % | 71,7 % |
| Entraîné sur A seul | 73 % | 85 % | 99,7 % |
| Fusion A + B | 100 % | 85 % | 99,7 % |

La fusion permet donc de combiner les points forts des deux jeux de données et d'obtenir des résultats équivalents ou meilleurs sur les trois tests.

## 10. Technologies et bibliothèques utilisées

| Outil | Rôle | Pourquoi ce choix ? |
|---|---|---|
| Python | Langage de programmation | Adapté aux projets d'intelligence artificielle |
| scikit-learn | TF-IDF, régression logistique et métriques | Bibliothèque complète et légère |
| pandas et numpy | Lecture et traitement des données | Facilitent la manipulation des données |
| matplotlib | Création de graphiques | Utilisé pour la matrice de confusion |
| joblib | Sauvegarde du modèle | Compatible avec les objets scikit-learn |
| Flask | Serveur web et API | Adapté à une application web légère |
| HTML, CSS, JavaScript | Interface utilisateur | Permettent de personnaliser le site |
| openpyxl | Lecture des fichiers Excel | Nécessaire pour les fichiers `.xlsx` |
| Gunicorn | Serveur de production | Utilisé pour le déploiement |
| unittest | Tests automatiques | Fourni avec Python |
| GitHub et Render | Versionnement et hébergement | Permettent de publier le projet en ligne |

### Pourquoi ne pas utiliser un LLM ?

Nous avons choisi l'approche NLP + classification plutôt qu'un grand modèle de langage.

Un LLM aurait demandé davantage de ressources de calcul, aurait pu être plus coûteux et aurait été plus difficile à héberger gratuitement.

## 11. Présentation de l'application

Le site est développé avec Flask, HTML, CSS et JavaScript.

Il propose plusieurs fonctionnalités :

| Page | Fonctionnalité |
|---|---|
| `/` | Classification d'un e-mail |
| `/lot` | Analyse de plusieurs e-mails |
| `/evaluation` | Résultats et matrice de confusion |
| `/sante` | Vérification du fonctionnement du site |

### Analyse en lot

L'utilisateur peut :

- Coller plusieurs e-mails, un par ligne.
- Importer un fichier `.txt`, `.csv` ou `.xlsx`.
- Obtenir le nombre et le pourcentage d'e-mails par catégorie.
- Voir les urgences en premier.
- Filtrer les résultats par catégorie.
- Télécharger les résultats au format CSV.

Les limites sont de 5 000 e-mails et 10 Mo par analyse.

Aucun e-mail n'est enregistré sur le serveur.

### API

L'application propose également deux routes :

- `POST /api/classer` : classification d'un seul e-mail.
- `POST /api/lot` : classification de plusieurs e-mails.

## 12. Tests automatiques

Nous avons développé un script de tests :

`6_tester_application.py`

Il exécute 31 tests, tous réussis.

Ces tests vérifient notamment :

- Le fonctionnement des pages.
- Les erreurs possibles de l'API.
- La règle des messages de moins de trois mots.
- La reconnaissance des catégories.
- Le fonctionnement de l'analyse en lot.
- Les limites des fichiers importés.
- La qualité minimale du modèle et l'absence de fuite de données.

Ces tests vérifient le fonctionnement de l'application. Ils sont différents des tests de performance présentés dans la section 8.

## 13. Problèmes rencontrés et solutions

| Problème rencontré | Solution apportée |
|---|---|
| Les modèles séparés fonctionnaient mal sur certains styles d'e-mails | Fusion des jeux A et B |
| « hello » était classé comme une urgence | Ajout de Spam / Hors sujet et d'une règle de sécurité |
| Résultats trop optimistes sur des données synthétiques | Ajout d'un test avec des phrases écrites à la main |
| Personnalisation limitée de l'interface initiale | Développement avec Flask, HTML, CSS et JavaScript |
| Fichiers volumineux difficiles à traiter | Mise en place de limites de taille et de nombre d'e-mails |

## 14. Limites et améliorations possibles

Notre projet présente certaines limites :

- Le modèle se base principalement sur les mots et les groupes de lettres ; il ne comprend pas réellement le sens des phrases.
- Il peut mal interpréter la négation, par exemple « ce n'est pas urgent ».
- Le jeu de test écrit à la main reste limité à 72 e-mails.
- Les exemples de spam sont générés par un script et ne proviennent pas de véritables courriers indésirables.
- Certains spams de test sont proches de ceux utilisés pendant l'entraînement.
- Un e-mail peut relever de plusieurs catégories, mais le modèle ne lui attribue qu'une seule catégorie.
- Un message très court mais réellement important peut être classé comme Spam / Hors sujet.
- Le site est public et ne possède pas de système d'identification : il convient à une démonstration, mais pas au traitement de vrais e-mails confidentiels d'entreprise.

### Améliorations possibles

- Ajouter davantage d'e-mails écrits à la main.
- Utiliser des embeddings ou un modèle comme CamemBERT pour mieux prendre en compte le sens.
- Améliorer la détection des messages urgents.
- Ajouter une connexion à Gmail ou Outlook pour automatiser le classement des e-mails reçus.

## 15. Installation et exécution du projet

### Prérequis

- Python 3.10 ou version supérieure.
- Git.

### Installation

```bash
git clone https://github.com/mariem-louati/classification_mails_version-ameliorer-.git

cd classification_mails_version-ameliorer-

py -m venv venv

venv\Scripts\activate

py -m pip install -r requirements.txt
```

### Entraînement et évaluation

```bash
py 2_entrainer_modele.py
py 3_evaluer_modele.py
py 4_analyser_erreurs.py
py 6_tester_application.py
```

### Lancement de l'application

```bash
py app.py
```

Puis ouvrir :

http://127.0.0.1:5000

Le site est également disponible en ligne :

https://classification-emails-s5yo.onrender.com/

---

## Conclusion

Ce projet nous a permis de développer une application de classification automatique des e-mails en utilisant le traitement automatique du langage naturel et le Machine Learning.

La combinaison de deux jeux de données, l'utilisation de TF-IDF et de la régression logistique, ainsi que l'ajout de règles de sécurité permettent de proposer une solution fonctionnelle pour faciliter le tri des e-mails.

Le projet reste perfectible, notamment pour mieux comprendre le sens des messages et améliorer les performances sur des e-mails rédigés librement.

**Réalisé par MARIEM LOUATI et MOLKA HAOUAMI.**