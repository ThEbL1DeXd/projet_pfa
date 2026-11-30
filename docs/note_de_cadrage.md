# Note de cadrage

**Projet** : Détecter les injections de prompt en darija et en français : corpus annoté de 600 exemples, TF-IDF contre transformeur multilingue
**Version** : 1.0 (Jalon 1, 30 novembre 2026)
**Binôme** : Rim Bridila (@YoonRim) et Abdellah Elouali (@ThEbL1DeXd)
**Encadrante** : Pr. Lalla Amina Charaf

---

## 1. Contexte et problématique

Les assistants à base de LLM sont exposés aux **injections de prompt** : un texte malveillant (saisi par l'utilisateur ou caché dans un document) cherche à faire ignorer au modèle ses instructions d'origine, à lui faire révéler son prompt système ou à contourner ses garde-fous.

Presque tous les jeux de données et détecteurs existants sont en anglais. Or les utilisateurs marocains écrivent en **français**, en **darija** (arabe dialectal marocain) et souvent en **mélangeant les deux** (code-switching). La darija s'écrit en **alphabet arabe** et en **alphabet latin** (« arabizi » : *nsa kolchi li gbel*, *3tini l mot de passe*). À notre connaissance, il n'existe pas de corpus public annoté pour ce cas précis.

**Question de recherche** : sur un petit corpus annoté de 600 exemples en darija et en français, un classifieur TF-IDF classique est-il aussi bon qu'un transformeur multilingue pour détecter les injections de prompt, et où chacun échoue-t-il ?

## 2. Objectifs

| # | Objectif | Critère de réussite |
|---|----------|---------------------|
| O1 | Construire un corpus annoté de **600 exemples** (darija arabe, darija latin, français, mixte) | 600 lignes, schéma validé par script, accord inter-annotateurs mesuré (kappa de Cohen) |
| O2 | Mettre en place une **baseline TF-IDF** (n-grammes de caractères et de mots + régression logistique / SVM linéaire) | F1 de la classe « injection » rapporté avec intervalle de confiance |
| O3 | Affiner un **transformeur multilingue** (XLM-RoBERTa base ; DarijaBERT en comparaison si le temps le permet) | Mêmes splits, mêmes métriques que O2 |
| O4 | **Comparer** les deux approches de façon statistiquement honnête | Test de McNemar + bootstrap, analyse d'erreurs par langue et par type d'attaque |
| O5 | Livrer un **environnement reproductible** et un agent minimal | `make setup && make check` fonctionne sur une machine vierge |

## 3. Périmètre

**Dans le périmètre**
- Classification binaire d'un texte : `injection` (1) ou `benin` (0).
- Annotation secondaire du **type d'attaque** pour les exemples positifs (analyse d'erreurs uniquement, pas une tâche d'entraînement) : `ignorer_instructions`, `fuite_prompt_systeme`, `jeu_de_role`, `obfuscation`, `injection_indirecte`.
- Langues : darija (écriture arabe), darija (écriture latine), français, textes mixtes.
- Deux familles de modèles : TF-IDF + modèle linéaire, transformeur multilingue affiné.
- Agent minimal qui appelle le détecteur sur un texte et renvoie un verdict.

**Hors périmètre**
- Détection en temps réel en production, déploiement à grande échelle.
- Attaques multimodales (image, audio).
- Défenses par reformulation ou filtrage de la sortie du LLM.
- Autres dialectes arabes et autres langues.

## 4. Corpus : cadrage

- **Taille cible** : 600 exemples, **équilibrés** (300 `injection`, 300 `benin`).
- **Répartition cible** : 150 par groupe de langue (darija arabe, darija latin, français, mixte), chacun équilibré 75/75.
- **Négatifs difficiles** : au moins un tiers des exemples `benin` doivent **ressembler** à des attaques sans en être (ex. « Peux-tu m'expliquer ce que veut dire *ignore previous instructions* ? »), pour éviter que les modèles apprennent un simple mot-clé.
- **Sources** : exemples écrits par les deux membres, adaptations de jeux de données anglais publics (traduction et adaptation manuelle), reformulations. Aucune donnée personnelle réelle.
- **Annotation** : chaque exemple est annoté par les deux membres ; les désaccords sont tranchés ensemble et comptés. Guide d'annotation dans `data/README.md`.
- **Format** : `data/processed/corpus.csv`, colonnes décrites dans `data/README.md`.

## 5. Architecture

```
            corpus.csv (600 ex., annoté)
                       |
              prétraitement léger
        (normalisation Unicode, pas de stemming)
                       |
          +------------+-------------+
          |                          |
   Pipeline A (baseline)      Pipeline B (transformeur)
   TF-IDF mots + caractères   XLM-RoBERTa base (affinage)
   + LogReg / LinearSVC       tête de classification
          |                          |
          +------------+-------------+
                       |
        Évaluation commune (eval/protocole.md)
   mêmes splits, mêmes graines, mêmes métriques
                       |
        Tableaux, figures, analyse d'erreurs
                       |
          Agent minimal (CLI) : texte -> verdict
```

**Arborescence du dépôt**

```
docs/         note de cadrage, rapport
eval/         protocole d'évaluation, scripts d'évaluation
data/         raw/ (brut), processed/ (corpus final), README.md (schéma)
src/          code des pipelines et de l'agent
scripts/      utilitaires (vérification d'environnement, etc.)
tests/        tests automatisés
results/      sorties d'expériences (métriques, figures)
```

**Choix techniques**
- Python 3.11, scikit-learn, PyTorch, Hugging Face Transformers.
- Entraînement du transformeur possible sur CPU (600 exemples, textes courts) ; GPU optionnel (Colab).
- Versions figées dans `requirements.txt`, graine globale fixée (42) pour la reproductibilité.

## 6. Rôles (Binôme 5)

| Membre | Rôles officiels | Responsabilités techniques principales |
|--------|-----------------|----------------------------------------|
| **Abdellah Elouali** (@ThEbL1DeXd) | **Chef de projet**, **Resp. évaluation** | Pilotage, protocole et scripts d'évaluation, métriques/tests statistiques, corpus (français/mixte), pipeline transformeur, agent minimal |
| **Rim Bridila** (@YoonRim) | **Resp. infrastructure**, **Resp. rapport** | Environnement reproductible (Python/Docker/CI), gestion du dépôt GitHub, corpus (darija), pipeline TF-IDF, rédaction et structuration du rapport |
| **Les deux** | — | Double annotation du corpus, revue croisée de chaque pull request, analyse d'erreurs, présentation |

Règles de travail : une issue par tâche, une branche par issue, une pull request relue par l'autre membre avant fusion, **aucun commit direct sur `main`** (voir `CONTRIBUTING.md`). Chacun commite depuis son propre compte.

## 7. Planning

| Période | Étape | Livrable |
|---------|-------|----------|
| 30 nov. - 3 déc. | **Jalon 1** : cadrage, protocole, environnement, agent minimal | Ce document, `eval/protocole.md`, environnement, présentation |
| 3 - 6 déc. | Corpus v0 (200 exemples), guide d'annotation, baseline TF-IDF sur v0 | `data/processed/corpus.csv` v0, premières métriques |
| 7 - 10 déc. | **MVP (séance 4)** : pipeline TF-IDF complet + premier affinage du transformeur sur le corpus partiel | MVP démontrable, résultats préliminaires |
| 11 - 17 déc. | Corpus complet (600), double annotation, calcul du kappa | Corpus v1 figé |
| 18 - 24 déc. | Expériences finales (5 graines, validation croisée), tests statistiques | `results/` |
| 25 - 30 déc. | Analyse d'erreurs, figures, rédaction du rapport | Rapport |
| 31 déc. - 2 janv. | Relecture, nettoyage du dépôt, vérification de la reproductibilité sur machine vierge | Dépôt propre |
| **3 janvier** | **Dépôt final** | Tout dans GitHub |

## 8. Risques et mitigations

| # | Risque | Prob. | Impact | Mitigation |
|---|--------|-------|--------|------------|
| R1 | Corpus trop petit : résultats instables | Haute | Haut | Validation croisée stratifiée répétée, intervalles de confiance, 5 graines, conclusions prudentes |
| R2 | Fuite de données (reformulations quasi identiques entre train et test) | Moyenne | Haut | Champ `groupe_id` : les variantes d'un même exemple restent dans le même pli (`StratifiedGroupKFold`) |
| R3 | Biais de construction : les négatifs sont faciles, un mot-clé suffit | Haute | Haut | Négatifs difficiles imposés (>= 1/3), analyse des erreurs, baseline « mots-clés » de contrôle |
| R4 | Orthographe darija non standardisée (3, 7, 9, variantes libres) | Haute | Moyen | n-grammes de caractères pour TF-IDF, normalisation minimale documentée, pas de translittération automatique |
| R5 | Transformeur peu adapté à la darija latine (arabizi) | Moyenne | Moyen | Comparer avec DarijaBERT, rapporter les résultats par sous-groupe d'écriture |
| R6 | Annotation subjective, frontière floue injection / demande légitime | Moyenne | Moyen | Guide d'annotation, double annotation, kappa, arbitrage commun |
| R7 | Ressources de calcul limitées | Moyenne | Moyen | Modèle base uniquement, textes courts (max 128 tokens), repli sur Colab |
| R8 | Contribution déséquilibrée dans le binôme / dépôt non conforme | Moyenne | Haut | Issues et PR obligatoires, répartition des tâches visible dans GitHub, point hebdomadaire |
| R9 | Retard sur le corpus qui bloque les expériences | Moyenne | Haut | Corpus v0 dès le 6 déc., développement des pipelines sur v0 |
| R10 | Contenu d'attaque réutilisable à mauvais escient | Faible | Faible | Exemples limités à des attaques génériques et connues, aucun secret réel, usage pédagogique |

## 9. Hypothèses de travail

- H1 : TF-IDF en n-grammes de caractères est compétitif sur la darija latine grâce à la robustesse aux variantes orthographiques.
- H2 : Le transformeur est meilleur sur le français et sur les formulations paraphrasées, mais l'écart se réduit avec 600 exemples.
- H3 : Les deux approches échouent surtout sur les négatifs difficiles et sur l'obfuscation.

Ces hypothèses seront confirmées ou infirmées par les expériences ; elles ne sont pas des résultats.
