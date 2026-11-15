# Cadrage et plan d'implementation

## Probleme a demontrer

Une application e-commerce subit une latence elevee sur l'historique client
(`Q2`) lorsque le volume des commandes augmente. L'hypothese initiale est que
l'absence d'un chemin d'acces selectif sur `(customer_id, order_date)` force un
travail disproportionnel, puis que la jointure vers `order_items` amplifie ce cout.
Cette hypothese doit etre confirmee par le plan reel, les lignes estimees/reelles
et les mesures; elle ne constitue pas encore une conclusion.

## Architecture

```mermaid
flowchart LR
  A[Runner Python / Locust] -->|5 operations ponderees| B[Oracle Database Free]
  B --> C[(Schema e-commerce)]
  B --> D[DBMS_XPLAN DISPLAY_CURSOR]
  A --> E[JSON et CSV de benchmark]
  D --> F[Plans baseline / optimized]
  E --> G[Comparaison p50/p95/p99, debit, erreurs]
  F --> G
  G --> H[Rapport et presentation]
```

## Jeu de donnees cible

- 50 000 clients;
- 10 000 produits et lignes de stock;
- 250 000 commandes sur deux ans;
- 1 a 5 articles par commande, soit environ 750 000 lignes;
- distribution deterministe controlee par `DATA_SEED`.

Le volume peut etre augmente sans changer le code. Le rapport final doit donner
les nombres reels (`COUNT(*)`) et la taille des segments, pas seulement les valeurs
configurees.

## Campagne experimentale

1. Initialiser les donnees et collecter les statistiques Oracle.
2. Executer un warm-up, puis trois mesures baseline de duree identique.
3. Capturer les plans reels avec `ALLSTATS LAST` et relever les acces, cardinalites,
   couts, lectures logiques et ecarts estimation/realite.
4. Formuler une action de tuning par preuve observee.
5. Appliquer les index et rafraichir les statistiques.
6. Executer trois mesures optimisees en alternant l'ordre A/B puis B/A.
7. Comparer p95, p50, p99, debit et taux d'erreur par operation.
8. Conclure PASS uniquement si Q2 gagne au moins 30 % en p95 et si aucune autre
   operation ne regresse de plus de 10 % sans justification.

## Backlog et jalons

| Jalon | Sortie verifiable | Etat initial |
|---|---|---|
| M1 Environnement | Oracle sain, connexion applicative | Pret a executer |
| M2 Donnees | Comptages, distribution, statistiques | Script fourni |
| M3 Baseline | 3 runs, plans Q1-Q5 | A executer |
| M4 Diagnostic | preuves et hypotheses classees | A produire |
| M5 Tuning | DDL justifie, statistiques a jour | Brouillon fourni |
| M6 Validation | comparaison, garde-fous, verdict | Outil fourni |
| M7 Livrables | rapport, graphiques, slides, demo | Squelettes fournis |

## Risques a controler

- caches et concurrence de la machine faussant un run unique;
- bind peeking et distributions trop uniformes masquant les cas difficiles;
- index ameliorant les lectures mais degradant les ecritures;
- statistiques collectees dans une condition differente entre A et B;
- transaction Q5 trop longue provoquant des verrous non representatifs;
- edition Free limitant certaines vues de monitoring.

Les vues optionnelles (`V$SQL`, SQL Monitor) ne sont pas requises par le runner.
`DBMS_XPLAN.DISPLAY_CURSOR` constitue la preuve portable minimale.
