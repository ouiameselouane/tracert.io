# Rapport technique — Oracle E-commerce Performance Lab

## Resume executif

> A completer avec le resultat chiffre, le verdict et la recommandation.

## Contexte, objectifs et criteres

- Cible: reduction d'au moins 30 % du p95 de Q2.
- Garde-fou: regression p95 maximale de 10 % pour Q1, Q3, Q4 et Q5.
- Mesures secondaires: p50, p99, debit et taux d'erreur.

## Architecture et environnement

Inserer le diagramme de `docs/PROJECT_PLAN.md`, les versions exactes, CPU, RAM,
OS, configuration Oracle et parametres du runner.

## Donnees et protocole

Documenter les comptages reels, distributions, warm-up, duree, concurrence,
repetitions et ordre des essais.

## Baseline

Inserer le tableau de metriques, les plans Q1-Q5 et les observations factuelles.

## Diagnostic

Pour chaque goulot: preuve, interpretation, hypothese, action et risque attendu.

## Optimisations

Documenter chaque DDL/changement SQL, son motif et son cout (stockage/ecriture).

## Comparaison avant/apres

Inserer `results/comparison.csv` sous forme de tableau et graphique p95. Inclure
les barres d'erreur ou la dispersion des repetitions, pas seulement la moyenne.

## Regressions, limites et conclusion

Donner le verdict PASS/FAIL, les regressions, les biais connus et les suites.
