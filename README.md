# ECS-SIMULACRE — moteur cognitif ECS + dashboard FastAPI

Moteur Entity-Component-System qui simule des boucles cognitives (perception,
memoire, intention) avec un dashboard FastAPI pour observer l'etat vivant.
Ce depot est aussi le chantier de l'organe universel de barre de progression
(completion-percentage) : chaque provider affiche un pourcentage MESURE
sur disque, jamais predit. 100 % = standalone reellement pousse.

## Installation

```bash
cd ECS-SIMULACRE
pip install -e .
cp .env.example .env   # puis remplir les valeurs reelles (jamais versionnees)
```

## Usage

```bash
python -m ecs_simulacre        # boucle moteur
uvicorn dashboard.app:app      # dashboard FastAPI
```

## Tests

```bash
pytest ECS-SIMULACRE
```

## Observabilite

Logging structure via logging.getLogger dans les modules moteur ;
le dashboard expose l'etat des systemes en HTTP.

## Rollback

Chaque version est un tag git. Revenir en arriere :

```bash
git checkout <tag-precedent>
```

## Sauvegarde / restauration

L'etat vit dans Neo4j + Qdrant (voir .env.example). Sauvegarde :
dump Neo4j (neo4j-admin dump) + snapshot de la collection Qdrant.
Restauration : recharger le dump puis re-pointer les URI dans .env.

## Licence

MIT — voir le fichier LICENSE.
