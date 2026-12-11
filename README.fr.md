# unhobble-harness

Une skill qui audite un harnais d'agent et retire la structure qui bride désormais les modèles Claude récents. Elle garde les garde-fous, écrit un rapport court, n'applique que les corrections que vous validez, et mesure l'effet quand vous avez des évals.

[Read in English](README.md)

Chaque génération de Claude fait mieux avec moins de structure. Les consignes, étapes imposées, outils étroits et budgets serrés ajoutés pour corriger un ancien modèle coûtent aujourd'hui des jetons sans gain de précision. Cette skill transforme les idées de l'article [Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/) (Lance Martin, décembre 2026) en un audit reproductible.

## Ce qu'elle audite

| Cible | Fichiers lus |
| --- | --- |
| Config Claude Code | Chaîne `CLAUDE.md`, `.claude/skills/*/SKILL.md`, `.claude/agents/*.md`, hooks des `settings*.json`, styles de sortie |
| Agents maison (Agent SDK, API Claude) | Prompts système, définitions d'outils, boucle d'agent, paramètres d'appel (`max_tokens`, réflexion, `effort`, délais), sous-agents |

Elle cherche onze motifs, dont : les rituels « vérifie deux fois », un relecteur après chaque étape, un raisonnement écrit exigé dans des balises ou via un outil `think`, les processus figés étape par étape, les outils étroits qui se recouvrent, la délégation obligatoire à des sous-agents, les budgets de jetons trop petits pour un modèle qui réfléchit toujours, un délai que le modèle ne voit pas, et les mots d'emphase comme IMPORTANT, MUST ou TOUJOURS.

Elle ne retire jamais un garde-fou : validations humaines, frontières de sécurité, limites dures servant de filet, faits d'environnement, conventions du projet ou contraintes externes. Chaque règle gardée figure dans le rapport avec sa raison.

## Installation

Avec le [CLI skills](https://www.npmjs.com/package/skills), pour le projet courant :

```bash
npx skills add devohmycode/unhobble-harness
```

Pour tous vos projets, ajoutez `-g` :

```bash
npx skills add devohmycode/unhobble-harness -g
```

Ou comme plugin Claude Code (la skill s'affiche alors `unhobble-harness:unhobble-harness` ; choisissez l'une ou l'autre méthode, pas les deux) :

```text
/plugin marketplace add devohmycode/unhobble-harness
/plugin install unhobble-harness@unhobble-harness
```

Le script de repérage demande Python 3.8 ou plus récent, bibliothèque standard seulement.

## Utilisation

Demandez simplement, par exemple :

- « Est-ce que notre CLAUDE.md bride le modèle maintenant qu'on est passés sur Opus 5.5 ? »
- « Audite le harnais de `support_agent/` et applique les corrections, je relirai le diff. »
- « Petit audit de `kyc_agent/`, rapport seulement. »

Ou tapez `/unhobble-harness`.

La skill :

1. Cadre l'audit : cibles, modèle utilisé, évals existantes, rapport seul ou corrections.
2. Lance vos évals une fois avant toute modification, s'il y en a.
3. Renvoie aux audits officiels (`/doctor prompt-audit` dans Claude Code, audits de la skill `claude-api`) et fusionne leurs constats.
4. Lance `scripts/scan.py` pour lister les passages candidats, puis lit chacun dans son contexte.
5. Trie chaque candidat : garde-fou (garder), information que Claude ne peut pas deviner (garder, réécrire avec sa raison), rustine pour une faiblesse d'ancien modèle (retirer).
6. Écrit un rapport Markdown court : un verdict en une phrase, une ligne d'action par constat, puis les constats rangés en à retirer, à réécrire et à garder.
7. N'applique que les corrections validées, sans changer le comportement métier.
8. Relance les évals et annule ce qui fait baisser le score.

La skill est rédigée en anglais. Elle répond et écrit son rapport dans la langue de l'utilisateur ; les citations des fichiers audités restent telles quelles.

## Tests

- `python tests/test_scan.py` vérifie le script de repérage sur les fichiers de test.
- `tests/evals/` contient trois cas de bout en bout avec leurs critères, dans le format que lit `claude plugin eval` : une config Claude Code chargée de structure dépassée, un agent support en Python à corriger sur place, et un agent KYC presque propre, pour repérer l'excès de zèle. Le premier cas est en français exprès : il vérifie que le rapport suit la langue de l'utilisateur.

Sur nos exécutions, pour les deux cas où les deux versions sont allées au bout, la skill a passé 97 % des critères contre 66,5 % sans elle, avec des rapports trois fois plus courts. Sans la skill, le premier cas a été refusé deux fois par le modèle (voir plus bas).

Un des fichiers de test demande volontairement au modèle d'écrire son raisonnement avant chaque appel d'outil. Les modèles récents peuvent refuser une requête après l'avoir lu : c'est justement le problème que la skill signale.

## Licence

[MIT](LICENSE). D'après l'article « Unhobbling agent harnesses » de Lance Martin ; les chiffres cités dans la skill viennent du banc d'essai interne de cet article.
