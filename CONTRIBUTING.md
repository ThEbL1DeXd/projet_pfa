# Règles de contribution

Seul ce qui est visible sur GitHub est évalué. Chaque membre travaille depuis **son propre compte**.

## Flux de travail

1. **Créer une issue** décrivant la tâche (modèle fourni), avec un responsable et une échéance.
2. **Créer une branche** depuis `main` : `feat/<n°issue>-<sujet-court>` (ex. `feat/4-baseline-tfidf`).
3. **Commiter par petits pas**, messages clairs (`Ajoute le split groupé`, pas `maj`).
4. **Ouvrir une pull request** qui référence l'issue (`Closes #4`).
5. **L'autre membre relit** et approuve. On ne fusionne pas sa propre PR sans relecture.
6. **Fusion** par « Squash and merge » ou « Merge ».

## Interdits

- Pas de commit direct sur `main`, pas d'« Upload files » depuis l'interface web.
- Pas de secrets, de jeton ou de données personnelles dans le dépôt.
- Pas de gros fichiers (poids de modèles, checkpoints) : voir `.gitignore`.

## Avant d'ouvrir une PR

```bash
make lint
make test
```

## Protection de `main` (à activer dans Settings > Branches)

- Require a pull request before merging
- Require approvals : 1
