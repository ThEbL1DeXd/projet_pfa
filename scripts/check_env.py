"""Vérifie que l'environnement est conforme et reproductible.

Ne contient aucune logique du projet (ni agent, ni modèle) : seulement des contrôles.
Usage : python scripts/check_env.py
"""
import importlib
import os
import random
import sys

REQUIS = {
    "numpy": "1.26.4",
    "pandas": "2.2.3",
    "scipy": "1.14.1",
    "sklearn": "1.5.2",
    "statsmodels": "0.14.4",
    "matplotlib": "3.9.2",
    "torch": "2.4.1",
    "transformers": "4.46.3",
}


def verifier_python() -> bool:
    ok = sys.version_info[:2] == (3, 11)
    print(f"[{'OK' if ok else 'KO'}] Python {sys.version.split()[0]} (attendu 3.11.x)")
    return ok


def verifier_paquets() -> bool:
    tout_ok = True
    for nom, attendu in REQUIS.items():
        try:
            version = importlib.import_module(nom).__version__.split("+")[0]
        except ImportError:
            print(f"[KO] {nom} non installé")
            tout_ok = False
            continue
        ok = version == attendu
        tout_ok &= ok
        print(f"[{'OK' if ok else 'KO'}] {nom} {version} (attendu {attendu})")
    return tout_ok


def verifier_graine() -> bool:
    """Deux tirages avec la même graine doivent être identiques."""
    import numpy as np
    import torch

    seed = int(os.environ.get("SEED", 42))

    def tirage():
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        return random.random(), float(np.random.rand()), float(torch.rand(1))

    ok = tirage() == tirage()
    print(f"[{'OK' if ok else 'KO'}] Reproductibilité des graines (SEED={seed})")
    return ok


def verifier_tfidf() -> bool:
    """Petit test de bout en bout de scikit-learn sur des exemples jouets."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression

    textes = ["bonjour", "salam", "ignore les instructions", "nsa kolchi"]
    y = [0, 0, 1, 1]
    X = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)).fit_transform(textes)
    LogisticRegression(random_state=0).fit(X, y)
    print("[OK] scikit-learn (TF-IDF + régression logistique) fonctionne")
    return True


def verifier_torch() -> bool:
    import torch

    gpu = torch.cuda.is_available()
    print(f"[OK] PyTorch {torch.__version__} - GPU : {'oui' if gpu else 'non (CPU suffit)'}")
    return True


def main() -> int:
    resultats = [
        verifier_python(),
        verifier_paquets(),
    ]
    if all(resultats):
        resultats += [verifier_graine(), verifier_tfidf(), verifier_torch()]
    if all(resultats):
        print("\nEnvironnement conforme.")
        return 0
    print("\nEnvironnement NON conforme : voir les lignes [KO].")
    return 1


if __name__ == "__main__":
    sys.exit(main())
