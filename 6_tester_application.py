"""ÉTAPE 6 : tester que l'APPLICATION fonctionne (pages, API, règles, qualité du modèle).

Lancer :  py 6_tester_application.py
Chaque test affiche OK ou FAIL. Aucun serveur à démarrer : on utilise le client de test de Flask.
"""
import io
import unittest
import pandas as pd
from app import app
from config import CATEGORIES, DONNEES, MAX_EMAILS_LOT, PRIORITE, SPAM


def classer(texte):
    """Appelle l'API comme le ferait le site."""
    return app.test_client().post("/api/classer", json={"email": texte})


class TestPages(unittest.TestCase):
    def test_page_accueil(self):
        self.assertEqual(app.test_client().get("/").status_code, 200)

    def test_page_evaluation(self):
        self.assertEqual(app.test_client().get("/evaluation").status_code, 200)

    def test_fichiers_du_design(self):
        c = app.test_client()
        self.assertEqual(c.get("/static/style.css").status_code, 200)
        self.assertEqual(c.get("/static/script.js").status_code, 200)

    def test_page_inconnue(self):
        self.assertEqual(app.test_client().get("/nimporte-quoi").status_code, 404)


class TestAPIErreurs(unittest.TestCase):
    def test_email_vide(self):
        self.assertEqual(classer("").status_code, 400)

    def test_email_espaces(self):
        self.assertEqual(classer("     ").status_code, 400)

    def test_email_trop_long(self):
        self.assertEqual(classer("bonjour " * 1000).status_code, 400)

    def test_sans_json(self):
        self.assertEqual(app.test_client().post("/api/classer").status_code, 400)


class TestFormatReponse(unittest.TestCase):
    def test_champs_et_probabilites(self):
        d = classer("Je voudrais prendre rendez-vous mardi prochain.").get_json()
        for champ in ["categorie", "confiance", "incertain", "raison", "probabilites"]:
            self.assertIn(champ, d)
        self.assertEqual(set(d["probabilites"]), set(CATEGORIES))       # les 6 catégories
        self.assertAlmostEqual(sum(d["probabilites"].values()), 100, delta=1)  # total = 100 %


class TestRegleTropCourt(unittest.TestCase):
    def test_mots_seuls_sont_du_spam(self):
        for texte in ["hello", "bonjour", "test", "salut", "ok", "???", "12345", "😀😀😀", "a b"]:
            with self.subTest(texte=texte):
                d = classer(texte).get_json()
                self.assertEqual(d["categorie"], SPAM)
                self.assertTrue(d["raison"])


class TestCategories(unittest.TestCase):
    CAS = {
        "Bonjour, ma commande n'est toujours pas arrivée, je veux un remboursement.": "Réclamation",
        "Je voudrais prendre rendez-vous mardi prochain.": "Demande de rendez-vous",
        "Pouvez-vous m'envoyer une attestation de scolarité ?": "Demande administrative",
        "URGENT : mon compte est bloqué, aidez-moi tout de suite !": "Urgence",
        "Pourriez-vous m'indiquer les horaires d'ouverture de votre service ?": "Demande d'information",
    }

    def test_une_phrase_claire_par_categorie(self):
        for texte, attendu in self.CAS.items():
            with self.subTest(attendu=attendu):
                self.assertEqual(classer(texte).get_json()["categorie"], attendu)


class TestSpamReel(unittest.TestCase):
    """Les messages que l'auteur avait essayés et qui étaient mal classés (Urgence) avant la catégorie Spam."""
    def test_messages_de_l_auteur(self):
        for texte in ["viens vite j'ai besoin de toi mon grand nounours",
                      "molka et mariem va construire nutone",
                      "mariem test test mawselha chay",
                      "asdfgh jklm qwerty",
                      "Félicitations, vous avez gagné 5000 euros, cliquez ici"]:
            with self.subTest(texte=texte):
                self.assertEqual(classer(texte).get_json()["categorie"], SPAM)


def lot_texte(texte):
    """Appelle l'analyse en lot avec du texte collé (un e-mail par ligne)."""
    return app.test_client().post("/api/lot", data={"texte": texte})


def lot_fichier(nom, contenu):
    """Appelle l'analyse en lot avec un fichier importé."""
    return app.test_client().post("/api/lot", data={"fichier": (io.BytesIO(contenu), nom)},
                                  content_type="multipart/form-data")


class TestAnalyseEnLot(unittest.TestCase):
    TEXTE = ("Bonjour, ma commande n'est toujours pas arrivée, je veux un remboursement.\n"
             "URGENT : mon compte est bloqué, aidez-moi tout de suite !\n"
             "hello\n"
             "Je voudrais prendre rendez-vous mardi prochain.")

    def test_page_et_fichier_exemple(self):
        c = app.test_client()
        self.assertEqual(c.get("/lot").status_code, 200)
        self.assertEqual(c.get("/exemple.csv").status_code, 200)

    def test_texte_colle_chiffres_et_pourcentages(self):
        r = lot_texte(self.TEXTE)
        self.assertEqual(r.status_code, 200)
        d = r.get_json()
        self.assertEqual(d["total"], 4)
        self.assertEqual(sum(v["nombre"] for v in d["resume"].values()), 4)
        self.assertAlmostEqual(sum(v["pourcentage"] for v in d["resume"].values()), 100, delta=0.5)
        self.assertEqual(set(d["resume"]), set(PRIORITE))   # les 6 catégories sont toutes comptées

    def test_urgences_en_premier(self):
        d = lot_texte(self.TEXTE).get_json()
        self.assertEqual(d["lignes"][0]["categorie"], "Urgence")
        self.assertEqual(d["lignes"][-1]["categorie"], SPAM)

    def test_fichier_csv_colonne_detectee(self):
        csv = "expediteur;objet;message\na@x.fr;Sujet;Je voudrais prendre rendez-vous mardi prochain.\n".encode("utf-8")
        d = lot_fichier("boite.csv", csv).get_json()
        self.assertEqual(d["total"], 1)
        self.assertEqual(d["lignes"][0]["categorie"], "Demande de rendez-vous")

    def test_fichier_csv_colonne_au_nom_inconnu(self):
        csv = "id,truc\n1,Pouvez-vous m'envoyer une attestation de scolarité ?\n".encode("utf-8")
        d = lot_fichier("x.csv", csv).get_json()
        self.assertEqual(d["lignes"][0]["categorie"], "Demande administrative")

    def test_csv_une_seule_colonne(self):
        for nom in ["message", "demande"]:
            csv = f"{nom}\nBonjour, je veux un rendez-vous\nMa commande est en retard\n".encode("utf-8")
            d = lot_fichier("x.csv", csv).get_json()
            self.assertEqual({l["email"] for l in d["lignes"]},
                             {"Bonjour, je veux un rendez-vous", "Ma commande est en retard"})

    def test_csv_colonnes_email_et_message(self):
        csv = "email,message\na@x.fr,Je voudrais prendre rendez-vous mardi.\n".encode("utf-8")
        d = lot_fichier("x.csv", csv).get_json()
        self.assertEqual(d["lignes"][0]["email"], "Je voudrais prendre rendez-vous mardi.")

    def test_csv_sans_en_tete(self):
        csv = "Je voudrais un rendez-vous.\nMa commande est en retard.\n".encode("utf-8")
        self.assertEqual(lot_fichier("x.csv", csv).get_json()["total"], 2)

    def test_gros_texte_colle(self):
        ligne = "Je voudrais prendre rendez-vous la semaine prochaine si possible, merci beaucoup. " * 2
        self.assertEqual(lot_texte("\n".join([ligne] * 4000)).status_code, 200)

    def test_fichier_exemple_fourni(self):
        with open("data/exemple_boite_mail.csv", "rb") as f:
            d = lot_fichier("exemple.csv", f.read()).get_json()
        self.assertEqual(d["total"], 42)
        self.assertEqual(sum(v["nombre"] for v in d["resume"].values()), 42)

    def test_erreurs(self):
        self.assertEqual(lot_texte("").status_code, 400)
        self.assertEqual(lot_texte("   \n  \n").status_code, 400)
        self.assertEqual(lot_fichier("doc.pdf", b"%PDF").status_code, 400)

    def test_limite_du_lot(self):
        beaucoup = "\n".join(f"Pourriez-vous m'indiquer les horaires numéro {i} ?" for i in range(MAX_EMAILS_LOT + 20))
        d = lot_texte(beaucoup).get_json()
        self.assertEqual(d["total"], MAX_EMAILS_LOT)
        self.assertTrue(d["tronque"])

    def test_meme_resultat_en_lot_et_un_par_un(self):
        """La version rapide (en lot) doit donner exactement les mêmes catégories que l'e-mail seul."""
        import joblib
        from classification import classer as un, classer_liste
        from config import MODELE
        modele = joblib.load(MODELE)
        textes = pd.read_csv(DONNEES).query("split == 'test_manuel'")["email_text"].tolist()
        self.assertEqual([r["categorie"] for r in classer_liste(modele, textes)],
                         [un(modele, t)["categorie"] for t in textes])


class TestSante(unittest.TestCase):
    def test_page_sante(self):
        r = app.test_client().get("/sante")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["statut"], "ok")


class TestQualiteDuModele(unittest.TestCase):
    """Garde-fou : si quelqu'un casse le modèle, ces tests le signalent."""
    @classmethod
    def setUpClass(cls):
        cls.df = pd.read_csv(DONNEES)

    def note(self, nom):
        from classification import predire_liste
        import joblib
        from config import MODELE
        d = self.df[self.df["split"] == nom]
        pred = predire_liste(joblib.load(MODELE), d["email_text"])
        return (d["category"].values == pred).mean()

    def test_e_mails_courts(self):
        self.assertGreaterEqual(self.note("test_ami"), 0.95)

    def test_e_mails_longs(self):
        self.assertGreaterEqual(self.note("test_synth"), 0.95)

    def test_e_mails_ecrits_a_la_main(self):
        self.assertGreaterEqual(self.note("test_manuel"), 0.75)

    def test_aucune_fuite_de_donnees(self):
        train = set(self.df[self.df["split"] == "train"]["email_text"])
        tests = set(self.df[self.df["split"] != "train"]["email_text"])
        self.assertEqual(len(train & tests), 0)

    def test_six_categories_presentes(self):
        self.assertEqual(set(self.df["category"]), set(CATEGORIES))


if __name__ == "__main__":
    unittest.main(verbosity=2)
