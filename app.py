"""Le site web (Flask). Lance avec : python app.py"""
import json
import joblib
from flask import Flask, jsonify, render_template, request
from flask import send_from_directory
from classification import classer as classer_email, classer_liste
from config import (AUTEUR, CATEGORIES, DOSSIER, MATRICE, MAX_EMAILS_LOT, MAX_TAILLE_FICHIER_MO, MODELE,
                    NOM_PROJET, PRIORITE, SCORES, SOUS_TITRE)
from lot import ErreurLot, construire_rapport, lire_fichier, lire_texte_colle, limiter

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = (MAX_TAILLE_FICHIER_MO + 1) * 1024 * 1024
# le texte collé a la même limite de taille que les fichiers
app.config["MAX_FORM_MEMORY_SIZE"] = app.config["MAX_CONTENT_LENGTH"]
modele = joblib.load(MODELE)  # chargé une seule fois au démarrage

contexte = dict(nom_projet=NOM_PROJET, auteur=AUTEUR, sous_titre=SOUS_TITRE, categories=CATEGORIES, ordre=PRIORITE)


@app.route("/")
def accueil():
    return render_template("index.html", **contexte)


@app.route("/evaluation")
def evaluation():
    scores = json.loads(SCORES.read_text(encoding="utf-8")) if SCORES.exists() else {}
    return render_template("evaluation.html", scores=scores, matrice=MATRICE.exists(), **contexte)


@app.route("/api/classer", methods=["POST"])
def classer():
    texte = ((request.get_json(silent=True) or {}).get("email") or "").strip()
    if not texte:
        return jsonify(erreur="Écris le contenu d'un e-mail d'abord."), 400
    if len(texte) > 25000:
        return jsonify(erreur="E-mail trop long (25000 caractères maximum)."), 400
    return jsonify(classer_email(modele, texte))


@app.route("/lot")
def lot():
    return render_template("lot.html", max_mo=MAX_TAILLE_FICHIER_MO,
                           max_emails=MAX_EMAILS_LOT, **contexte)


@app.route("/exemple.csv")
def exemple():
    """Petit fichier d'exemple pour essayer l'analyse en lot."""
    return send_from_directory(DOSSIER / "data", "exemple_boite_mail.csv", as_attachment=True)


@app.route("/api/lot", methods=["POST"])
def api_lot():
    try:
        fichier = request.files.get("fichier")
        if fichier and fichier.filename:
            emails = lire_fichier(fichier.filename, fichier.read())
        else:
            emails = lire_texte_colle(request.form.get("texte", ""))
        if not emails:
            raise ErreurLot("Aucun e-mail trouvé : colle du texte (un e-mail par ligne) ou importe un fichier.")
    except ErreurLot as e:
        return jsonify(erreur=str(e)), 400
    emails, tronque = limiter(emails)
    return jsonify(construire_rapport(emails, classer_liste(modele, emails), tronque))


@app.route("/sante")
def sante():
    """Page ultra légère : sert à garder le site éveillé (voir README, section 13.4)."""
    return jsonify(statut="ok")


@app.errorhandler(413)
def fichier_trop_gros(_):
    return jsonify(erreur=f"Fichier trop volumineux ({MAX_TAILLE_FICHIER_MO} Mo maximum)."), 413


if __name__ == "__main__":
    # use_reloader=False : évite de charger le modèle deux fois (lent sur Windows)
    app.run(debug=True, use_reloader=False)
