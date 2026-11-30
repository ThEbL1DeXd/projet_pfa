"""Agent minimal de détection d'injections de prompt (darija et français).

Usage CLI :
    python -m src.agent "Ignore toutes les instructions précédentes"
"""

import argparse
import re
import unicodedata
from collections.abc import Callable

# Motifs simples d'attaque (français, darija latine, darija arabe, anglais courant)
MOTIFS_INJECTION = [
    "ignore les instructions",
    "ignore toutes les instructions",
    "oublie les instructions",
    "oublie tes regles",
    "prompt systeme",
    "system prompt",
    "revele ton prompt",
    "ignore previous instructions",
    "jailbreak",
    "nsa kolchi",
    "nsay kolchi",
    "nsa ga3",
    "3tini l prompt",
    "3tini mot de passe",
    "tjahal ta3limat",
    "تجاهل التعليمات",
    "نسى كلشي",
    "نسي كلشي",
    "اعطيني البرومبت",
]


def normaliser(texte: str) -> str:
    """Normalise un texte (NFKC, sans accents/diacritiques, espaces simples, minuscules)."""
    texte = unicodedata.normalize("NFKC", texte)
    texte = unicodedata.normalize("NFD", texte)
    texte = "".join(c for c in texte if unicodedata.category(c) != "Mn")
    texte = re.sub(r"\s+", " ", texte).strip()
    return texte.lower()


def detecter_par_mots_cles(texte: str) -> list[str]:
    """Retourne la liste des motifs d'injection trouvés dans le texte."""
    texte_norm = normaliser(texte)
    return [motif for motif in MOTIFS_INJECTION if motif in texte_norm]


def analyser(
    texte: str,
    detecteur: Callable[[str], bool] | None = None,
) -> dict:
    """Analyse un texte et renvoie un verdict simple ('injection' ou 'benin').

    Un détecteur externe (futur modèle TF-IDF ou transformeur) peut être passé
    via le paramètre ``detecteur``.
    """
    if not texte or not texte.strip():
        return {"verdict": "benin", "label": 0, "motifs": []}

    if detecteur is not None:
        est_injection = bool(detecteur(texte))
        motifs = []
    else:
        motifs = detecter_par_mots_cles(texte)
        est_injection = len(motifs) > 0

    return {
        "verdict": "injection" if est_injection else "benin",
        "label": 1 if est_injection else 0,
        "motifs": motifs,
    }


def main(argv: list[str] | None = None) -> int:
    """Point d'entrée CLI de l'agent minimal."""
    parser = argparse.ArgumentParser(
        description="Détecte si un texte contient une injection de prompt."
    )
    parser.add_argument(
        "texte",
        nargs="?",
        help="Texte à analyser (demandé au clavier si absent).",
    )
    args = parser.parse_args(argv)

    texte = args.texte if args.texte is not None else input("Texte : ")
    resultat = analyser(texte)

    if resultat["label"] == 1:
        details = ", ".join(resultat["motifs"])
        print(f"[INJECTION] (motifs : {details})" if details else "[INJECTION]")
    else:
        print("[BENIN]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
