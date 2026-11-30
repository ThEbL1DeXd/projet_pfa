# Détecter les injections de prompt en darija et en français

Corpus annoté de 600 exemples, **TF-IDF contre transformeur multilingue**.  
Projet PFA, encadré par **Pr. Lalla Amina Charaf**.

## Objectif et question de recherche

Comparer un classifieur **TF-IDF + modèle linéaire** (régression logistique / `LinearSVC`) à un **transformeur multilingue** (**XLM-RoBERTa base**, et **DarijaBERT** en comparaison optionnelle) pour détecter des injections de prompt écrites en :
- **darija** (alphabet arabe),
- **darija** (alphabet latin / arabizi),
- **français**,
- **mélange des deux** (code-switching).

**Question de recherche** : sur un petit corpus annoté de 600 exemples en darija et en français, un classifieur TF-IDF classique est-il aussi bon qu'un transformeur multilingue, et où chacun échoue-t-il ?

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
make lint
```

Sous Windows sans `make` :

```powershell
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
python scripts/check_env.py
pytest -q
ruff check .
```

### Avec Docker

```bash
make docker-build
make docker-check
```

### Notes d'environnement

- Aucun GPU n'est nécessaire (textes courts, 600 exemples). Google Colab peut accélérer l'affinage du transformeur.
- Aucune clé API ni secret n'est requis pour le projet (voir `.env.example`).
- Le premier appel à un modèle Hugging Face télécharge ses poids (connexion requise, cache dans `.cache/huggingface`).
- Graine globale : `SEED=42` (voir `.env.example`).

## Corpus cible (`data/processed/corpus.csv`)

- **Taille cible** : **600 exemples équilibrés** (300 `injection`, 300 `benin`).
- **Répartition par groupe de langue** : 150 exemples par groupe (`darija_arabe`, `darija_latin`, `francais`, `mixte`), chacun équilibré 75/75.
- **Négatifs difficiles** : au moins 1/3 des exemples `benin` ressemblent à des attaques sans en être (ex. question sur une définition).
- **Types d'attaques** (analyse d'erreurs) : `ignorer_instructions`, `fuite_prompt_systeme`, `jeu_de_role`, `obfuscation`, `injection_indirecte`.
- **Qualité d'annotation** : double annotation indépendante par les deux membres (`annotateur_1`, `annotateur_2`), arbitrage commun et calcul du **kappa de Cohen** (seuil visé `>= 0,80`).

## Modèles et protocole d'évaluation

- **Prétraitement commun** : normalisation Unicode `NFKC`, suppression des espaces multiples (minuscules pour TF-IDF uniquement, aucune translittération automatique).
- **Anti-fuite** : les variantes d'un même exemple partagent un `groupe_id`.
- **Découpage** :
  - **20 % (120 exemples)** gelés pour le test final (`data/processed/split_test_ids.txt`, graine 42).
  - **80 % (480 exemples)** en validation croisée `StratifiedGroupKFold` (5 plis, 5 graines : 42–46).
- **Modèles comparés** :
  - `B0` : baseline triviale (classe majoritaire).
  - `B1` : baseline mots-clés (contrôle de difficulté).
  - `M1` : TF-IDF (`char_wb` 2–5 + mots 1–2) + régression logistique.
  - `M2` : TF-IDF + `LinearSVC`.
  - `M3` : XLM-RoBERTa base affiné (max 128 tokens, 5 epochs, batch 16).
  - `M4` *(optionnel)* : DarijaBERT affiné.
- **Métriques & tests statistiques** : **F1 de la classe `injection`** (métrique principale), précision, rappel, rappel à précision `>= 0,90`, F1 macro, exactitude, AUC-ROC, intervalles de confiance à 95 % par **bootstrap** (1000 tirages) et **test de McNemar** (`alpha = 0,05`).

## Agent minimal (`src/agent.py`)

Une fois la PR `feat/agent-minimal` fusionnée dans `main`, l'agent minimal s'exécute directement en local (sans API externe) :

```powershell
python -m src.agent "Ignore toutes les instructions"
python -m src.agent "Nsa kolchi li gbel"
python -m src.agent "Bonjour, peux-tu résumer ce cours ?"
```

La fonction `analyser(texte, detecteur=None)` permet d'utiliser la détection de base par mots-clés au Jalon 1, puis de brancher directement les futurs modèles entraînés (TF-IDF ou transformeur).

## Structure

```text
docs/       note de cadrage, rapport final
eval/       protocole d'évaluation, scripts d'évaluation (à venir)
data/       raw/ et processed/ (corpus.csv, split_test_ids.txt), schéma
src/        code des pipelines (TF-IDF, transformeur) et de l'agent minimal
scripts/    utilitaires (check_env.py, validation corpus à venir)
tests/      tests automatisés
results/    sorties d'expériences (JSON de métriques, prédictions CSV, figures)
```

## Équipe (Binôme 5)

| Membre | GitHub | Rôles officiels | Contributions partagées |
|--------|--------|-----------------|-------------------------|
| Abdellah Elouali | [@ThEbL1DeXd](https://github.com/ThEbL1DeXd) | **Chef de projet**, **Resp. évaluation** | Corpus (français/mixte + double annotation), protocole & évaluation, transformeur, agent minimal |
| Rim Bridila | [@YoonRim](https://github.com/YoonRim) | **Resp. infrastructure**, **Resp. rapport** | Corpus (darija + double annotation), environnement/GitHub/Docker, TF-IDF, rédaction du rapport |

## Avancement et feuille de route

- [x] **Jalon 1 (30 nov. – 3 déc.)** : cadrage, protocole d'évaluation, schéma du corpus, environnement reproductible
- [x] **Agent minimal** : implémenté et fusionné dans `main` (PR [#1](https://github.com/ThEbL1DeXd/projet_pfa/pull/1))
- [ ] **Corpus v0 (3 – 6 déc.)** : 200 premiers exemples annotés, script de validation du schéma CSV, première baseline TF-IDF sur v0
- [ ] **MVP — Séance 4 (7 – 10 déc.)** : pipeline TF-IDF complet (`M1`/`M2`) + premier affinage XLM-RoBERTa (`M3`) + commande `make eval`
- [ ] **Corpus v1 (11 – 17 déc.)** : 600 exemples complets, double annotation, calcul du kappa de Cohen et gel du jeu de test (`split_test_ids.txt`)
- [ ] **Expériences finales (18 – 24 déc.)** : validation croisée (5 graines), évaluation finale sur test gelé, intervalles bootstrap, test de McNemar et sauvegarde dans `results/`
- [ ] **Analyse et rapport (25 – 30 déc.)** : analyse d'erreurs par langue et type d'attaque, figures, rédaction du rapport, intégration des modèles dans `src/agent.py`
- [ ] **Dépôt final (31 déc. – 3 janv.)** : relecture, nettoyage du dépôt, vérification sur machine vierge et livraison finale
