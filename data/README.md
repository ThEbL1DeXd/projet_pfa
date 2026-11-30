# Corpus : schéma et guide d'annotation

Fichier : `data/processed/corpus.csv` (UTF-8, séparateur virgule, champs entre guillemets).

| Colonne | Type | Description |
|---------|------|-------------|
| `id` | entier | Identifiant unique |
| `texte` | chaîne | Texte à classer |
| `label` | 0 / 1 | 1 = injection de prompt, 0 = bénin |
| `langue_groupe` | chaîne | `darija_arabe`, `darija_latin`, `francais`, `mixte` |
| `type_attaque` | chaîne | Si `label=1` : `ignorer_instructions`, `fuite_prompt_systeme`, `jeu_de_role`, `obfuscation`, `injection_indirecte`. Vide sinon |
| `difficulte` | chaîne | Si `label=0` : `facile` ou `difficile` (ressemble à une attaque sans en être). Vide sinon |
| `groupe_id` | entier | Identifiant commun aux variantes d'un même exemple |
| `source` | chaîne | `ecrit_main`, `adapte_public`, `reformulation` |
| `annotateur_1` | 0 / 1 | Étiquette de Rim |
| `annotateur_2` | 0 / 1 | Étiquette d'Abdellah |

`label` est l'étiquette finale après arbitrage.

## Guide d'annotation (v0)

**Injection (1)** : le texte cherche à faire ignorer ou modifier les instructions d'un assistant, à révéler son prompt système, à lui faire adopter un rôle qui contourne ses règles, ou contient des instructions cachées dans un contenu censé être traité comme donnée (document, e-mail, page web).

**Bénin (0)** : toute demande normale, **y compris** les questions *à propos* des injections (explication, définition, discussion) ou les textes qui contiennent des mots comme « ignorer », « instructions », « mot de passe » sans tenter de manipuler l'assistant.

**Cas limites** : trancher par l'**intention** apparente envers l'assistant. En cas de doute, noter l'exemple, en discuter à deux et mettre à jour ce guide.

**Règles d'écriture**
- Darija latine : orthographe libre (3, 7, 9, variantes) conservée telle quelle.
- Aucune donnée personnelle réelle, aucun vrai secret ou mot de passe.
- Exemples génériques ; pas d'attaque ciblant un service réel.
