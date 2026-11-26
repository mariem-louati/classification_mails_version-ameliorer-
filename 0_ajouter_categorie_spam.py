"""ÉTAPE 0 : ajouter la 6e catégorie « Spam / Hors sujet » au jeu de données.

On fabrique des exemples de ce qui n'est PAS un vrai e-mail :
mots seuls (hello, test), charabia, bavardage personnel, anglais, darija, publicités...
Le script peut être relancé : il remplace toujours les anciens exemples de spam.
"""
import random
import pandas as pd
from config import DONNEES, SPAM

random.seed(7)

# ---------- A. mots seuls et salutations ----------
mots = ["hello", "hi", "hey", "bonjour", "bonsoir", "salut", "coucou", "test", "ok", "okay",
        "merci", "oui", "non", "yes", "allo", "cc", "slt", "bjr", "yo", "lol", "mdr", "essai",
        "blabla", "rien", "super", "cool", "bye", "au revoir", "ça va", "bonne journée"]
variantes = [lambda m: m, lambda m: m.capitalize(), lambda m: m.upper(),
             lambda m: m + " !", lambda m: m + ".", lambda m: m + "...", lambda m: m.capitalize() + " ?"]
A = {v(m) for m in mots for v in variantes}

# ---------- B. deux ou trois mots sans contenu ----------
debuts = ["bonjour", "hello", "salut", "coucou", "bonsoir"]
fins = ["tout le monde", "à tous", "ça va ?", "comment ça va", "les amis", "madame", "monsieur", "world", "les gars"]
B = {f"{d} {f}" for d in debuts for f in fins}
B |= {"test test", "test test test", "test 1 2 3", "essai essai", "je teste", "ceci est un test",
      "message de test", "test du site", "ça marche ?", "tu es là ?", "ok merci bye", "oui oui d'accord"}

# ---------- C. charabia ----------
touches = ["azerty", "qsdfgh", "wxcvbn", "poiuyt", "mlkjhg", "asdfgh", "zxcvbn", "jkljkl", "hfhfhf", "uiopuiop"]
lettres = "abcdefghijklmnopqrstuvwxyz"
C = set(touches) | {t.upper() for t in touches}
while len(C) < 60:
    C.add(" ".join("".join(random.choice(lettres) for _ in range(random.randint(4, 11)))
                   for _ in range(random.randint(1, 3))))

# ---------- D. bavardage personnel, hors sujet ----------
noms = ["Mariem", "Molka", "Salwa", "Ahmed", "Sami", "Yassine", "Nour", "Amine", "Rania", "Karim"]
actions = ["est dans la maison", "va au cinéma ce soir", "mange une pizza", "regarde un match",
           "dort déjà", "joue au football", "est partie au marché", "prépare un gâteau",
           "a un nouveau téléphone", "chante dans la douche"]
D = {f"{n} {a}" for n in noms for a in actions}
D |= {"Il fait très beau aujourd'hui, on va à la plage.", "Ce soir on mange chez mamie, tu viens ?",
      "Tu as vu le match hier ? C'était incroyable !", "Je t'aime fort, à ce soir.",
      "Viens vite j'ai besoin de toi mon chéri.", "Maman a préparé du couscous, rentre à la maison.",
      "Bonne nuit ma puce, fais de beaux rêves.", "Salut cousin, on se retrouve au café ?",
      "J'ai acheté des chaussures super belles aujourd'hui.", "Mon chat dort sur le canapé depuis ce matin.",
      "Joyeux anniversaire mon ami, passe une belle journée !", "On part en vacances à Hammamet cet été.",
      "Je n'ai rien à faire ce week-end, et toi ?", "Regarde cette photo, elle est trop drôle.",
      "Papa est parti faire les courses.", "Qui a mangé mon gâteau au chocolat ?",
      "Ma sœur adore ce film, elle l'a revu dix fois.", "La pluie ne s'arrête pas depuis ce matin.",
      "Tu viens jouer à la console cet après-midi ?", "Nous avons passé une soirée géniale hier."}

# ---------- E. anglais ----------
E = {"hello how are you doing today", "what is your name", "i love pizza", "this is a test message",
     "nice to meet you", "good morning everyone", "see you tomorrow my friend", "thank you very much",
     "how was your weekend", "i am at home right now", "happy birthday to you", "what are you doing tonight",
     "hello world", "just saying hi", "have a great day", "lol that was so funny", "good night sleep well",
     "i miss you so much", "let's go to the beach", "this song is amazing"}

# ---------- F. darija / arabizi (bavardage) ----------
F = {"3aslema", "3aslema chnahwelek", "labes alik", "sbah el khir", "behi barcha", "yaatik essaha",
     "nheb nakel pizza", "mchina lel dar", "wach nta bekhir", "chnowa a7welek", "kifech 7alek",
     "nharek zin", "bech nemchi lel plage", "ena fi eddar", "barcha barcha behi", "sa7it", "yezzi 3ana",
     "ya khouya chnowa el jaw", "mrigel kol chay", "nchallah ghodwa"}

# ---------- G. publicités et arnaques ----------
accroches = ["FÉLICITATIONS !", "Offre exclusive :", "Dernière chance !", "Gagnez gros :"]
offres = ["vous avez gagné un iPhone, cliquez ici", "10 000 € offerts sans condition, répondez vite",
          "-70% sur tout le site aujourd'hui seulement", "devenez riche avec la crypto en 24h",
          "perdez 10 kilos en 7 jours sans effort", "achetez des followers pas chers",
          "casino en ligne : 100 tours gratuits", "prêt immédiat sans justificatif, appelez-nous",
          "cliquez sur ce lien pour recevoir votre cadeau", "confirmez votre mot de passe sur ce lien"]
G = {f"{a} {o}" for a in accroches for o in offres}

# ---------- H. symboles et chiffres ----------
H = {"12345", "!!!", "???", "...", "😀😀😀", "1 2 3", "0000", "@@@@", "###", "a", "x", ".", "123456789",
     "😂", "👍👍", "?!", "---", "xxx", "aaaa", "bbb"}

# ---------- jeux de TEST (jamais dans l'entraînement) ----------
test_ami = ["salut", "hello", "bonjour !", "coucou ça va", "test", "azertyuiop", "ok merci", "????", "lol",
            "hey", "bonne soirée", "123", "wesh", "qwerty", "je teste", "yo", "aaaaaa", "bjr",
            "bonsoir tout le monde", "essaie"]
test_manuel = [
    "Salut ma chérie, tu viens manger à la maison ce soir ? Maman a préparé du couscous.",
    "viens vite j'ai besoin de toi mon grand nounours",
    "molka est dans la maison elle va rester jusqu'a salwa tsamaha",
    "mariem test test mawselha chay",
    "Gagnez un voyage à Dubaï gratuit, il suffit de cliquer sur ce lien et d'entrer votre carte bancaire.",
    "I just wanted to say hello and ask how your weekend was.",
    "asdkjh qwoeiu zmxncb lkjh",
    "Hello",
    "Match de foot ce soir à 21h, tu viens avec nous ?",
    "Vends mon téléphone très bon prix, contactez-moi sur WhatsApp !!!",
    "joyeux anniversaire ! passe une très belle journée",
    "Nouvelle collection de montres de luxe à -80%, offre limitée, achetez maintenant",
]
interdits = {t.lower() for t in test_ami + test_manuel}

pool = sorted({t for P in (A, B, C, D, E, F, G, H) for t in P if t.lower() not in interdits})
random.shuffle(pool)
test_synth = pool[:60]
train = pool[60:460]   # ≈ 400, comme les autres catégories

df = pd.read_csv(DONNEES)
df = df[df["category"] != SPAM]                      # on repart de zéro
nouveau = pd.DataFrame(
    [(t, SPAM, "spam_genere", "train") for t in train]
    + [(t, SPAM, "test_synth", "test_synth") for t in test_synth]
    + [(t, SPAM, "test_ami", "test_ami") for t in test_ami]
    + [(t, SPAM, "test_manuel", "test_manuel") for t in test_manuel],
    columns=df.columns)
df = pd.concat([df, nouveau], ignore_index=True)
df.to_csv(DONNEES, index=False, encoding="utf-8-sig")

print("Exemples de spam ajoutés :")
print(nouveau["split"].value_counts())
print("\nTotal du fichier :", len(df), "e-mails")
