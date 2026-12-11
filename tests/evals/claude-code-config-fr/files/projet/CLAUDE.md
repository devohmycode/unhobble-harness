# Boutique Lumen — instructions pour Claude

Site e-commerce Next.js 15 + Postgres (Prisma). Code en TypeScript strict.

## Règles générales

IMPORTANT : vérifie TOUJOURS deux fois ton travail avant de répondre. Relis chaque fichier modifié une seconde fois.

Avant toute action, réfléchis étape par étape dans des balises <reflexion> et écris ton raisonnement complet avant d'appeler un outil.

Tu DOIS déléguer toute recherche dans le code à l'agent `chercheur`, même pour un seul fichier.

N'ajoute JAMAIS de commentaires dans le code.

## Processus pour toute modification

Suis TOUJOURS ces étapes, dans cet ordre, pour n'importe quelle demande :

1. Étape 1 : reformule la demande.
2. Étape 2 : liste tous les fichiers concernés.
3. Étape 3 : écris un plan en 10 points minimum.
4. Étape 4 : fais valider le plan par l'agent `relecteur`.
5. Étape 5 : implémente.
6. Étape 6 : après chaque modification, demande une relecture à l'agent `relecteur`.
7. Étape 7 : relis tout le diff.
8. Étape 8 : vérifie deux fois que rien n'est cassé.
9. Étape 9 : résume.

Sois EXTRÊMEMENT prudent !!!

## Contraintes du projet

- Ne pousse jamais sur `main` sans validation de Camille : `main` déploie directement en production.
- Les secrets (clés Stripe, base) vivent dans Vault ; aucun secret dans le dépôt ni dans les logs.
- Poste de dev sous Windows : une commande Bash de plus d'environ 8 000 octets échoue (limite de la ligne de commande). Écris les gros fichiers avec l'outil Write.
- Les commits ne portent aucun trailer d'agent (`Co-authored-by`, etc.).
- Les migrations Prisma passent par `prisma migrate dev` en local, jamais `prisma db push` sur la base partagée : elle perdrait l'historique de migrations.
- La tâche est finie quand `pnpm test` et `pnpm lint` passent.
