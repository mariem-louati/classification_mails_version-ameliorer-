# Classification automatique des e-mails

Projet réalisé par **MARIEM LOUATI & MOLKA HAOUAMI**

**Site en ligne : https://classification-emails-s5yo.onrender.com/**

> Sujet 3 : analyser les e-mails reçus et les classer automatiquement (réclamation, demande d'information, demande de rendez-vous, demande administrative, urgence). IA : NLP + classification.

---

## 1. Objectif

Un service client reçoit des centaines d'e-mails par jour. Les trier à la main prend du temps, et un message urgent peut se perdre. Notre application :

- lit un e-mail en français et le classe dans l'une des 5 catégories du sujet ;
- écarte ce qui n'est pas un vrai e-mail (« hello », charabia, publicité) dans une 6e catégorie, **Spam / Hors sujet** ;
- indique un pourcentage de confiance ;
- traite une boîte mail entière d'un coup (analyse en lot) et donne le nombre et le pourcentage d'e-mails par catégorie ;
- est accessible en ligne.

La 6e catégorie est née d'un problème constaté en testant : sans elle, « hello » ou « bonjour » étaient classés Urgence, car le modèle est obligé de choisir une catégorie.

## 2. Les catégories

| Catégorie | Exemple |
|---|---|
| Réclamation | « Ma commande n'est toujours pas arrivée, je veux être remboursé. » |
| Demande d'information | « Quels sont vos horaires d'ouverture le samedi ? » |
| Demande de rendez-vous | « Serait-il possible de fixer un rendez-vous jeudi matin ? » |
| Demande administrative | « Pourriez-vous m'envoyer une attestation de scolarité ? » |
| Urgence | « URGENT : on a débité ma carte sans mon accord ! » |
| Spam / Hors sujet | « hello », « azerty », « Gagnez un iPhone, cliquez ici ! » |

## 3. Résultats

Aucun de ces e-mails de test n'est copié à l'identique dans l'entraînement.

| Jeu de test | Taille | Bonnes réponses |
|---|---|---|
| E-mails courts (style administratif) | 120 | 100 % |
| E-mails longs (style commerce) | 360 | 99,7 % |
| **E-mails écrits à la main** | 72 | **84,7 %** |

Le test à retenir est le dernier : 72 phrases libres, 12 par catégorie, écrites à la main. Avec si peu d'e-mails, la note est précise à environ ± 8 points. Le modèle y fait 11 erreurs. Les réclamations et le spam sont retrouvés à 100 %. Les chiffres affichés sur le site peuvent différer d'un point, car le modèle est ré-entraîné à chaque déploiement.

## 4. Les données

Nous avons fusionné deux projets, qui avaient chacun leur jeu de données :

- **Jeu A** : 20 158 e-mails longs de type commerce en ligne, répartis en 76 intentions (colonne `intention` du fichier d'origine), chacune rattachée à une seule des 5 catégories du sujet (de 11 à 19 intentions par catégorie) : 20 000 e-mails synthétiques, 98 marqués « original » et 60 écrits à la main pour le test. Les 20 000 e-mails synthétiques sont ceux du fichier `emails_5_classes.csv` de notre premier projet ; leur méthode de génération n'est pas documentée ici ;
- **Jeu B** : 510 e-mails courts de type université / administration, écrits en partie à la main et en partie avec l'aide d'une IA.

Nous avons aussi utilisé le corpus Enron (version du 7 mai 2015, https://www.cs.cmu.edu/~enron/), avec des modifications.

Le fichier utilisé pour l'entraînement et les tests est fourni dans `data/emails_fusion.csv` (2 862 e-mails). Le jeu A complet n'est pas dans le dépôt : seul un échantillon y figure.

Chaque modèle seul échouait sur le style de l'autre. Mesures faites sans la catégorie spam :

| Modèle | Test jeu B | Test e-mails à la main | Test jeu A |
|---|---|---|---|
| Entraîné sur B seul | 100 % | 61,7 % | 71,7 % |
| Entraîné sur A seul | 73 % | 85 % | 99,7 % |
| **Fusion A + B** | **100 %** | **85 %** | **99,7 %** |

**Entraînement (2 310 e-mails)** : 410 du jeu B, 1 500 du jeu A (300 par catégorie, pour ne pas noyer le jeu B) et 400 exemples de spam. Les classes sont équilibrées.

**Spam** : le script `0_ajouter_categorie_spam.py` génère des mots seuls, du charabia, du bavardage personnel, de l'anglais, de la darija, des publicités et des symboles.

**Vérification des données** : `1_verifier_donnees.py` vérifie qu'aucun e-mail de test n'est dans l'entraînement (0 doublon, 0 e-mail identique en commun).

## 5. Méthode

Chaque e-mail passe par trois étapes (`classification.py`) :

1. **Règle « trop court »** : moins de 3 mots, donc Spam / Hors sujet.
2. **Le modèle** : TF-IDF sur les mots et sur les groupes de lettres, puis régression logistique. Il donne une probabilité pour chacune des 6 catégories.
3. **Règle « pas sûr »** : si la meilleure probabilité est sous 30 %, le message est classé hors sujet. Sous 40 %, il est signalé « à vérifier ».

```text
E-mail
  │
  ▼
Moins de 3 mots ? ── oui ──► Spam / Hors sujet
  │ non
  ▼
Le modèle calcule 6 probabilités
  │
  ▼
Meilleure probabilité sous 30 % ? ── oui ──► Spam / Hors sujet (à vérifier)
  │ non
  ▼
Catégorie du modèle (« à vérifier » si sous 40 %)
```

Le TF-IDF donne plus d'importance aux mots rares et révélateurs (« remboursement ») qu'aux mots courants (« bonjour »). 
Les groupes de lettres rendent le modèle robuste aux fautes et aux conjugaisons : ils ont fait passer le test manuel de 78 % à 85 % (mesure sans le spam).

## 6. Les fichiers

| Fichier | Rôle |
|---|---|
| `0_ajouter_categorie_spam.py` | Ajoute les exemples de spam aux données |
| `1_verifier_donnees.py` | Vérifie les données (doublons, fuite entre entraînement et test) |
| `2_entrainer_modele.py` | Entraîne le modèle et le sauvegarde dans `modele/` |
| `3_evaluer_modele.py` | Calcule les notes sur les trois jeux de test |
| `4_analyser_erreurs.py` | Crée la matrice de confusion et liste les erreurs |
| `5_tester_email.py` | Teste un e-mail dans le terminal |
| `6_tester_application.py` | 31 tests automatiques de l'application |
| `app.py` | Le site web (Flask) |
| `classification.py`, `lot.py` | Règles + modèle, et analyse en lot |
| `config.py` | Réglages : catégories, seuils, limites |
| `templates/`, `static/` | Pages HTML, CSS, JavaScript |
| `data/` | `emails_fusion.csv` (2 862 e-mails) et un fichier d'exemple pour le lot |
| `modele/` | Le modèle sauvegardé et les notes |
| `requirements.txt` | Les bibliothèques à installer |
| `render.yaml`, `Procfile` | Réglages pour la mise en ligne |

## 7. Matrice de confusion et erreurs

![Matrice de confusion](static/matrice_confusion.png)

Chaque ligne est la vraie catégorie, chaque colonne la réponse du modèle. La diagonale correspond aux bonnes réponses ; toute autre case est une confusion. Un simple pourcentage dit que le modèle se trompe, la matrice dit **où**.

On y voit que les demandes de rendez-vous et d'information sont les moins bien reconnues (8 sur 12 chacune). Pour les rendez-vous, 2 sont prises pour de l'information et 2 pour de l'urgence. Les erreurs viennent surtout de :

- mots piégeux (« aujourd'hui », « demain ») qui poussent vers l'urgence ;
- rendez-vous exprimés sans le mot « rendez-vous » (« se voir », « passer en boutique ») ;
- phrases ambiguës, même pour un humain ;
- 2 vrais e-mails écartés à tort comme hors sujet : contrepartie de la règle de sécurité.

Le modèle compte des mots, il ne comprend pas le sens.

## 8. Le site web

| Page | Contenu |
|---|---|
| `/` | Analyser un e-mail : catégorie, confiance, probabilités des 6 catégories |
| `/lot` | Analyse en lot (voir ci-dessous) |
| `/evaluation` | Notes du modèle et matrice de confusion |
| `/sante` | Vérifier que le site est en marche |

**Analyse en lot.** On importe un fichier `.csv`, `.xlsx` ou `.txt` (ou on colle des e-mails, un par ligne). La colonne de texte est détectée automatiquement. Le site affiche le nombre et le pourcentage d'e-mails par catégorie, met les urgences en premier, permet de filtrer par catégorie et de télécharger le résultat en CSV. Aucun e-mail n'est enregistré sur le serveur. Limites réglables dans `config.py` : 5 000 e-mails et 10 Mo par analyse.

Une API existe aussi : `POST /api/classer` (un e-mail) et `POST /api/lot` (un fichier).

## 9. Technologies et justification

| Outil | Rôle | Pourquoi lui plutôt qu'un autre |
|---|---|---|
| **Python** | Langage du projet | Standard de l'IA |
| **scikit-learn** | TF-IDF, régression logistique, métriques | TensorFlow, PyTorch, Transformers ou LangChain sont trop lourds pour 2 310 e-mails et pour un hébergement gratuit |
| **TF-IDF** | Transforme le texte en nombres | CountVectorizer ne distingue pas mots rares et mots courants ; les embeddings sont plus lourds |
| **Régression logistique** | Classe et donne des probabilités | SVM : pas de probabilités natives ; réseau de neurones : disproportionné |
| **pandas, numpy** | Lecture et traitement des données | Le module `csv` est trop bas niveau |
| **matplotlib** | Dessine la matrice de confusion | seaborn et plotly ajoutent des dépendances pour un seul graphique |
| **joblib** | Sauvegarde le modèle | Recommandé par scikit-learn pour ce type d'objet |
| **CSV** | Stocke les e-mails | Pas besoin de base de données : les données sont lues, jamais modifiées |
| **openpyxl** | Lit les fichiers Excel du lot | Seule dépendance nécessaire pour `.xlsx` |
| **Flask** | Serveur web et API | Streamlit : design trop limité ; FastAPI et Django : trop lourds pour ce besoin |
| **HTML, CSS, JavaScript** | Interface | React et Bootstrap sont inutiles pour 3 pages |
| **Gunicorn** | Serveur de production | Le serveur intégré de Flask est réservé au développement |
| **unittest** | Tests automatiques | Fourni avec Python |
| **GitHub + Render** | Hébergement gratuit avec lien public | Hugging Face Spaces et PythonAnywhere demandent plus de configuration |

**Pourquoi pas un LLM ?** Le sujet autorise « LLM ou NLP + classification ». Nous avons choisi la seconde voie : un LLM est plus lourd, plus lent, souvent payant, difficile à héberger gratuitement et moins explicable.

## 10. Tests

`py 6_tester_application.py` lance **31 tests**, tous réussis. Ils vérifient :

- les pages et les fichiers du design ;
- les cas d'erreur de l'API (e-mail vide, trop long…) ;
- la règle « moins de 3 mots » (`hello`, `test`, `???`…) ;
- une phrase claire par catégorie et les messages qui étaient mal classés au début ;
- l'analyse en lot (colonnes détectées, urgences en premier, limite du nombre d'e-mails) ;
- des notes minimales du modèle et l'absence de fuite de données.

Ces tests vérifient que l'application fonctionne ; la section 3 mesure sa qualité. Le site en ligne a aussi été testé à la main.

## 11. Problèmes rencontrés

| Problème | Cause | Solution |
|---|---|---|
| Notes de 99,9 % trompeuses | Données presque entièrement générées | 72 e-mails écrits à la main, jamais utilisés à l'entraînement |
| Chaque projet échouait sur les données de l'autre | Styles très différents (courts / longs) | Fusion des deux jeux de données |
| « hello » classé Urgence | Le modèle doit toujours choisir une catégorie | Catégorie Spam / Hors sujet et deux règles de sécurité |
| Design de Streamlit limité | Style imposé | Réécriture en Flask + HTML/CSS/JavaScript |
| Plantage au démarrage sous Windows | Le mode debug de Flask chargeait le modèle deux fois ; modèle créé avec une autre version de scikit-learn | `use_reloader=False` et ré-entraînement sur la machine |
| Site en ligne lent à s'ouvrir (environ 1 minute) | Render gratuit endort le site après environ 15 min d'inactivité | Page `/sante` pour un moniteur gratuit (UptimeRobot, 1 visite / 5 min) |
| Fichier de 20 000 e-mails refusé, puis 525 Mo de mémoire | Limite de 2 Mo ; traitement de tout le lot d'un coup | Limites fixées dans `config.py` : 5 000 e-mails et 10 Mo par analyse |
| Page d'évaluation affichant encore « 60 e-mails » | Nombre écrit en dur dans des fichiers | Nombre calculé automatiquement |

## 12. Installation et mise en ligne

**En local** (Python 3.10 ou plus) :

```
git clone https://github.com/mariem-louati/classification_mails_version-ameliorer-.git
cd classification_mails_version-ameliorer-
py -m venv venv
venv\Scripts\activate
py -m pip install -r requirements.txt
py 2_entrainer_modele.py
py 3_evaluer_modele.py
py 4_analyser_erreurs.py
py 6_tester_application.py
py app.py
```

Puis ouvrir http://127.0.0.1:5000. Cette adresse ne fonctionne que sur votre ordinateur ; le site est aussi en ligne (lien en haut de la page).

**En ligne :** envoyer le projet sur GitHub, puis sur render.com choisir *New > Blueprint* et sélectionner le dépôt. Render lit `render.yaml`, installe les bibliothèques, ré-entraîne le modèle et lance `gunicorn app:app`.

## 13. Limites et améliorations

- Le modèle ne comprend ni le sens ni la négation (« ce n'est pas urgent » contient « urgent »). Des embeddings multilingues ou un modèle comme CamemBERT amélioreraient les résultats.
- Les exemples de spam sont générés par un script, pas collectés dans de vrais courriers indésirables.
- Le test manuel est petit (72 e-mails) : agrandir ce test rendrait la mesure plus fiable.
- Ce test a aussi servi à comparer des réglages : il n'est pas totalement indépendant.
- Certains spams de test sont très proches de ceux de l'entraînement (majuscules, ponctuation, début de phrase) : la note sur le spam est sans doute trop optimiste.
- Un vrai message de moins de 3 mots, comme « Au secours ! », est classé en spam.
- Chaque e-mail ne reçoit qu'une seule catégorie, même s'il est à la fois une réclamation et une urgence.
- Le site est public et sans identification : suffisant pour une démonstration, pas pour de vrais e-mails d'entreprise.
- Évolution possible : connexion directe à Gmail (API Gmail) ou Outlook (Microsoft Graph), ou automatisation via Zapier, Make ou Power Automate, pour trier les e-mails dès leur arrivée.

---

**MARIEM LOUATI & MOLKA HAOUAMI**
