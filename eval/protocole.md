# Protocole d'évaluation (version 1)

Statut : première version, à raffiner après le corpus v0. Toute modification passe par une pull request et est datée dans la section « Historique ».

## 1. Question évaluée

Un classifieur **TF-IDF + modèle linéaire** et un **transformeur multilingue affiné** détectent-ils aussi bien les injections de prompt en darija et en français ? Sur quels sous-groupes diffèrent-ils ?

## 2. Tâche et données

- **Tâche** : classification binaire d'un texte, `injection` (classe positive, 1) ou `benin` (0).
- **Corpus** : `data/processed/corpus.csv`, 600 exemples cibles, équilibrés (300 / 300).
- **Sous-groupes d'analyse** : `langue_groupe` (darija_arabe, darija_latin, francais, mixte), `type_attaque` (positifs uniquement), `difficulte` (`facile` / `difficile`, pour les négatifs).
- **Prétraitement commun** : normalisation Unicode NFKC, suppression des espaces multiples, **pas** de passage en minuscules pour le transformeur (le tokenizer le gère), minuscules pour TF-IDF. Aucune translittération automatique.

## 3. Découpage des données (anti-fuite)

1. Les variantes d'un même exemple (reformulation, traduction, obfuscation) partagent un `groupe_id`.
2. **Jeu de test final** : 20 % du corpus (120 exemples), tiré **une seule fois**, stratifié par (étiquette x langue_groupe), groupé par `groupe_id`, graine 42. Il est gelé (`data/processed/split_test_ids.txt`) et **n'est pas utilisé** pour choisir les hyperparamètres.
3. **Validation croisée** sur les 80 % restants : `StratifiedGroupKFold`, 5 plis, répétée avec 5 graines (42, 43, 44, 45, 46) pour la sélection des hyperparamètres et la comparaison principale.
4. Le **même découpage** (mêmes identifiants) est utilisé pour tous les modèles.
5. Évaluation finale : réentraînement sur les 480 exemples, mesure sur les 120 du test gelé, 5 graines pour le transformeur (l'entraînement TF-IDF est déterministe).

## 4. Modèles comparés

| Id | Modèle | Détails |
|----|--------|---------|
| B0 | Baseline triviale | Classe majoritaire (contrôle) |
| B1 | Baseline « mots-clés » | Règles : présence d'une liste de motifs d'attaque (contrôle de la difficulté du corpus) |
| M1 | TF-IDF + régression logistique | n-grammes de caractères (2-5, `char_wb`) + mots (1-2) |
| M2 | TF-IDF + LinearSVC | mêmes features |
| M3 | XLM-RoBERTa base affiné | max 128 tokens, lr dans {2e-5, 3e-5}, 5 epochs, batch 16 |
| M4 (optionnel) | DarijaBERT affiné | mêmes réglages que M3 |

Les hyperparamètres de M1/M2 (C, plages de n-grammes) et de M3 (lr, epochs) sont choisis **uniquement** par validation croisée, jamais sur le test.

## 5. Métriques

**Principale** : **F1 de la classe `injection`**.

**Secondaires** : précision et rappel de la classe `injection`, F1 macro, exactitude (accuracy), AUC-ROC (si le modèle fournit un score), matrice de confusion.

**Pourquoi le rappel compte** : un faux négatif (injection non détectée) est plus grave qu'un faux positif. On rapporte donc aussi le **rappel à précision >= 0,90** quand c'est calculable.

**Par sous-groupe** : toutes les métriques ci-dessus, par `langue_groupe` et par `type_attaque` (rappel uniquement pour ce dernier).

**Coût** : temps d'entraînement, temps d'inférence moyen par exemple, taille du modèle sur disque.

## 6. Comparaison statistique

- **Incertitude** : moyenne et écart-type sur les plis et les graines ; intervalle de confiance à 95 % par **bootstrap** (1000 rééchantillonnages) sur le jeu de test.
- **Test de significativité** : **test de McNemar** entre M1 (ou le meilleur TF-IDF) et M3 sur les prédictions du test gelé ; niveau 0,05. Avec 120 exemples, la puissance est limitée : on rapporte aussi la taille de l'écart et on ne conclut pas à une « supériorité » sans test ni intervalle.
- Aucune conclusion sur un sous-groupe de moins de 30 exemples sans le signaler explicitement.

## 7. Qualité de l'annotation

- Double annotation indépendante de **tous** les exemples (étiquette et type d'attaque).
- **Kappa de Cohen** rapporté pour l'étiquette et pour le type d'attaque. Seuil visé : >= 0,80 sur l'étiquette. En dessous, révision du guide d'annotation et ré-annotation des cas litigieux.
- Les désaccords sont arbitrés ensemble ; leur nombre est rapporté.

## 8. Analyse d'erreurs

- Liste des faux positifs et faux négatifs de chaque modèle, classés manuellement (négatif difficile mal classé, obfuscation, code-switching, orthographe, etc.).
- Exemples qualitatifs (anonymisés, sans secret réel) dans le rapport.
- Comparaison des erreurs communes et spécifiques à M1 et M3.

## 9. Reproductibilité

- Graine globale fixée ; toutes les graines listées dans `results/`.
- Versions des bibliothèques figées dans `requirements.txt` ; `make setup && make check` doit réussir sur machine vierge.
- Chaque expérience écrit dans `results/<date>_<modele>/` : configuration (JSON), métriques (JSON), prédictions (CSV), hash du commit.
- Commande de référence (à implémenter pendant le MVP) : `make eval`.

## 10. Menaces à la validité

| Menace | Réponse |
|--------|---------|
| Petit effectif, variance élevée | CV répétée, IC bootstrap, prudence dans les conclusions |
| Corpus écrit par les mêmes personnes (style homogène) | Reconnu comme limite ; sources variées si possible |
| Négatifs trop faciles | Négatifs difficiles imposés, baseline mots-clés B1 |
| Fuite par variantes d'un même exemple | `groupe_id` et découpage groupé |
| Surapprentissage au jeu de test | Test gelé, utilisé une seule fois en fin de projet |
| Résultats non généralisables à d'autres attaques ou dialectes | Mentionné dans les limites du rapport |

## 11. Critères de succès (version 1)

- Corpus de 600 exemples validé par script, kappa >= 0,80.
- Les quatre familles de modèles (B0, B1, M1/M2, M3) évaluées avec le même protocole.
- Un tableau comparatif avec intervalles de confiance et un test de McNemar.
- Une analyse d'erreurs par langue et type d'attaque.

## Historique

| Date | Changement |
|------|-----------|
| 2026-11-30 | Version 1 (Jalon 1) |
