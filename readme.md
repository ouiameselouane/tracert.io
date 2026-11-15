# Oracle E-commerce Performance Lab

Laboratoire DBA reproductible pour mesurer, expliquer et optimiser une charge
e-commerce sur Oracle Database Free. Le critere principal est une reduction d'au
moins **30 % de la latence p95** du scenario cible, sans regression significative
sur les autres operations.

## Perimetre

Le projet couvre cinq operations critiques :

| ID | Operation | Poids initial | Indicateur |
|---|---|---:|---|
| Q1 | Recherche de produits par categorie | 35 % | p50/p95, debit |
| Q2 | Historique des commandes client | 25 % | p50/p95 |
| Q3 | Consultation du stock par SKU | 20 % | p50/p95 |
| Q4 | Tableau de bord des ventes | 10 % | p95, cout du plan |
| Q5 | Reservation de stock (transaction) | 10 % | p95, erreurs/verrous |

Le scenario cible par defaut est `Q2`. Une regression superieure a 10 % du p95
d'une autre operation doit etre analysee et documentee.

## Demarrage rapide

Prerequis : Docker Desktop (ou un moteur compatible Compose), Python 3.9+ et
environ 8 Go d'espace disque libre.

```bash
cp .env.example .env
# Renseigner ORACLE_PASSWORD et APP_PASSWORD avec deux mots de passe locaux forts.
docker compose up -d oracle
make venv
make wait
make bootstrap
make baseline
make plans PHASE=baseline
make tune
make benchmark
make plans PHASE=optimized
make compare
```

Les mots de passe de `.env.example` sont volontairement vides. Choisir deux mots
de passe locaux forts dans `.env`, qui est ignore par Git, et ne jamais les
reutiliser dans un environnement partage.

`make bootstrap` accorde a l'utilisateur applicatif uniquement la lecture de
`V_$SESSION`, `V_$SQL`, `V_$SQL_PLAN` et `V_$SQL_PLAN_STATISTICS_ALL`, necessaire
a `DBMS_XPLAN.DISPLAY_CURSOR`. Aucun role DBA n'est accorde.

## Resultats

- `results/<run>/summary.json` : metriques globales et par operation ;
- `results/<run>/requests.csv` : mesures agregees compatibles tableur ;
- `results/plans/<phase>/` : plans `DBMS_XPLAN` ;
- `results/comparison.md` : comparaison avant/apres et verdict du critere ;
- `results/comparison.csv` : source des graphiques du rapport.

Les dossiers `results/` et `reports/figures/` sont conserves par Git via un
fichier `.gitkeep`, mais les sorties generees sont ignorees.

## Reproductibilite du benchmark

Avant chaque comparaison, utiliser la meme image Oracle, le meme jeu de donnees,
les memes valeurs de `BENCHMARK_*`, et une machine au repos. Le runner execute un
warm-up non mesure, puis une phase mesuree. Chaque fichier de synthese enregistre
le seed, la concurrence, la duree, l'identifiant de commit et les erreurs.

Pour limiter l'effet du cache, alterner l'ordre des essais sur plusieurs repetitions
(A/B puis B/A) au lieu de vider artificiellement les caches Oracle. Une campagne
finale doit comporter au moins trois repetitions par variante.

## Structure

```text
compose.yaml             Oracle Database Free local
sql/                     schema, statistiques, tuning et requetes documentees
src/tracert_lab/          generation, benchmark, plans et comparaison
workload/locustfile.py    charge interactive Locust (connexion Oracle directe)
docs/                    architecture, protocole et journal des decisions
reports/                 rapport technique et presentation a completer
results/                 sorties versionnables selectionnees
```

Voir [docs/PROJECT_PLAN.md](docs/PROJECT_PLAN.md) pour le plan d'implementation,
les risques et la definition de termine.

La CI GitHub execute les tests unitaires et la compilation Python. La campagne
Oracle reste locale, car elle exige une image volumineuse et des conditions de
benchmark controlees.
