# Détecter les injections de prompt en darija et en français

Corpus annoté de 600 exemples, **TF-IDF contre transformeur multilingue**.
Projet PFA, Pr. Lalla Amina Charaf.

## Objectif

Comparer un classifieur TF-IDF + modèle linéaire à un transformeur multilingue (XLM-RoBERTa) pour détecter des injections de prompt écrites en darija (alphabet arabe et latin), en français ou en mélange des deux.

## Documents

| Document | Contenu |
|----------|---------|
| [`docs/note_de_cadrage.md`](docs/note_de_cadrage.md) | Objectif, périmètre, architecture, rôles, planning, risques |
| [`eval/protocole.md`](eval/protocole.md) | Protocole d'évaluation (v1) |
| [`data/README.md`](data/README.md) | Schéma du corpus et guide d'annotation |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Flux issues / branches / pull requests |

## Installation (environnement reproductible)

Prérequis : Python 3.11, `make`, `git`.

```bash
git clone https://github.com/ThEbL1DeXd/projet_pfa.git
cd projet_pfa
make setup     # crée .venv, installe les dépendances figées
make check     # vérifie versions, graines, scikit-learn, PyTorch
make test
```

Sous Windows sans `make` :

```powershell
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
python scripts/check_env.py
```

### Avec Docker

```bash
make docker-build
make docker-check
```

### Notes

- Aucun GPU n'est nécessaire (textes courts, 600 exemples). Google Colab peut accélérer l'affinage du transformeur.
- Le premier appel à un modèle Hugging Face télécharge ses poids (connexion requise, cache dans `.cache/huggingface`).
- Graine globale : `SEED=42` (voir `.env.example`).

## Structure

```
docs/       note de cadrage
eval/       protocole d'évaluation
data/       raw/ et processed/ (corpus), schéma
src/        code des pipelines et de l'agent
scripts/    utilitaires (check_env.py)
tests/      tests automatisés
results/    sorties d'expériences
```

## Équipe

| Membre | GitHub |
|--------|--------|
| Rim Bridila | [@YoonRim](https://github.com/YoonRim) |
| Abdellah Elouali | [@ThEbL1DeXd](https://github.com/ThEbL1DeXd) |

## Avancement

- [x] Jalon 1 : cadrage, protocole, environnement
- [ ] Agent minimal (en cours)
- [ ] MVP (séance 4, 7-10 décembre)
- [ ] Dépôt final (3 janvier)
