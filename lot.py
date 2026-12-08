"""Analyse en lot : lire un fichier (ou du texte collé), puis construire le rapport (chiffres, pourcentages)."""
import io
from collections import Counter

import pandas as pd

from config import MAX_EMAILS_LOT, PRIORITE, SPAM

# Noms de colonne reconnus automatiquement pour trouver le texte des e-mails
# (les noms "email" et "mail" sont en dernier : ils désignent souvent l'adresse de l'expéditeur)
NOMS_COLONNES = ["email_text", "message", "messages", "texte", "text", "contenu", "corps",
                 "body", "content", "courriel", "email", "e-mail", "mail"]


class ErreurLot(ValueError):
    """Problème avec le fichier ou le texte envoyé (le message est affiché à l'utilisateur)."""


def trouver_colonne(df):
    normal = {str(c).strip().lower(): c for c in df.columns}
    for nom in NOMS_COLONNES:
        if nom in normal:
            return normal[nom]
    # sinon : la colonne de texte dont les valeurs sont les plus longues en moyenne
    texte = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]
    if not texte:
        raise ErreurLot("Aucune colonne de texte trouvée dans le fichier.")
    return max(texte, key=lambda c: df[c].astype(str).str.len().mean())


def _lire_csv(contenu):
    for encodage in ("utf-8-sig", "latin-1"):
        try:
            lignes = contenu.decode(encodage).splitlines()
            premiere = lignes[0].strip().strip('"') if lignes else ""
            # une première ligne qui finit par . ? ! est un e-mail : le fichier n'a pas d'en-tête
            if premiere.endswith((".", "?", "!")):
                return pd.DataFrame({"email_text": [l.strip().strip('"') for l in lignes]})
            # le séparateur est cherché dans l'en-tête seulement
            separateur = max(",;\t|", key=premiere.count)
            if separateur not in premiere:
                separateur = "\x1f"   # une seule colonne
            return pd.read_csv(io.BytesIO(contenu), sep=separateur, encoding=encodage)
        except UnicodeDecodeError:
            continue
        except Exception:
            raise ErreurLot("Impossible de lire ce fichier CSV.")
    raise ErreurLot("Encodage du fichier non reconnu (utilise UTF-8).")


def _nettoyer(valeurs):
    emails = [str(v).strip() for v in valeurs if v is not None and str(v).strip() not in ("", "nan", "None")]
    return [e[:25000] for e in emails]


def lire_fichier(nom, contenu):
    """Retourne la liste des e-mails contenus dans un fichier .csv, .xlsx ou .txt."""
    extension = nom.lower().rsplit(".", 1)[-1] if "." in nom else ""
    if extension == "csv":
        df = _lire_csv(contenu)
        return _nettoyer(df[trouver_colonne(df)])
    if extension in ("xlsx", "xls"):
        try:
            df = pd.read_excel(io.BytesIO(contenu))
        except ImportError:
            raise ErreurLot("Lecture Excel indisponible : enregistre le fichier en .csv.")
        except Exception:
            raise ErreurLot("Impossible de lire ce fichier Excel.")
        return _nettoyer(df[trouver_colonne(df)])
    if extension == "txt":
        return _nettoyer(contenu.decode("utf-8-sig", errors="replace").splitlines())
    raise ErreurLot("Format non pris en charge : utilise un fichier .csv, .xlsx ou .txt.")


def lire_texte_colle(texte):
    """Un e-mail par ligne."""
    return _nettoyer((texte or "").splitlines())


def limiter(emails):
    """Garde au maximum MAX_EMAILS_LOT e-mails. Retourne (liste, a_ete_tronque)."""
    return emails[:MAX_EMAILS_LOT], len(emails) > MAX_EMAILS_LOT


def construire_rapport(emails, resultats, tronque=False):
    """Chiffres, pourcentages et liste triée (urgences d'abord)."""
    total = len(emails)
    compte = Counter(r["categorie"] for r in resultats)
    resume = {c: {"nombre": compte.get(c, 0), "pourcentage": round(100 * compte.get(c, 0) / total, 1)}
              for c in PRIORITE}
    lignes = [dict(n=i + 1, email=e, categorie=r["categorie"], confiance=r["confiance"],
                   a_verifier=bool(r["incertain"]), raison=r["raison"])
              for i, (e, r) in enumerate(zip(emails, resultats))]
    lignes.sort(key=lambda l: (PRIORITE.index(l["categorie"]), -l["confiance"]))
    return dict(
        total=total, tronque=tronque, resume=resume,
        a_verifier=sum(l["a_verifier"] for l in lignes),
        confiance_moyenne=round(sum(r["confiance"] for r in resultats) / total, 1),
        lignes=lignes,
    )
