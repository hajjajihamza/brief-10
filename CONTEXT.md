# Fiche de contexte du projet

Cette fiche résume l'état du dépôt au 17 décembre 2026. Elle sert de point de départ aux prochaines sessions de travail ; le code reste la source de vérité en cas de divergence.

## Projet

- **Nom :** Digital Banking Management System (DBMS), pour FinBank Solutions.
- **But :** API REST de gestion bancaire avec rôles administrateur, gestionnaire et client ; affectations client–gestionnaire ; comptes courant et épargne ; dépôts, retraits et virements ; historique et règles de sécurité financière.
- **Langue du dépôt :** documentation et noms métier majoritairement en français ; échanges avec l'utilisateur en français.
- **Stack :** Python 3.12+, FastAPI, Pydantic 2, SQLAlchemy 2, PostgreSQL 17, Alembic, `uv`, Docker Compose.

## Instructions de travail

- Lire cette fiche et `README.md` avant de poursuivre une tâche importante.
- Respecter les changements déjà présents dans le dépôt. Au moment de la rédaction, les fichiers `.idea/PythonProject.iml` et `.idea/pythonproject.iml` ont des modifications locales ; ne pas les écraser ni les inclure dans des changements sans rapport.
- Conserver l'architecture modulaire par fonctionnalité : `router → service → repository → SQLAlchemy`, avec schémas Pydantic et mappers explicites.
- Les règles métier appartiennent aux services, pas aux routers. Les modules doivent s'appeler via leurs services, et non par accès direct aux repositories d'un autre module.
- Utiliser `Decimal` pour les montants, transactions SQL atomiques pour les opérations et migrations Alembic versionnées pour le schéma.
- Garder les identifiants et secrets hors du dépôt ; `.env` est local, `.env.example` doit être partageable.
- Ne pas considérer les fonctionnalités décrites dans le README comme déjà implémentées : vérifier le code avant de conclure.

## Architecture réellement présente

```text
app/
├── main.py                       # Application FastAPI, routers rôles/utilisateurs
├── core/
│   ├── config.py                 # DATABASE_URL via pydantic-settings/.env
│   ├── database.py               # Engine, SessionLocal, Base, get_db
│   ├── abstract/base_repository.py
│   ├── schema/pagination_schema.py
│   └── seeder/                   # Orchestration du seed
└── modules/
    ├── roles/                    # modèle, schémas, CRUD lecture/suppression, seed
    ├── users/                    # modèle, schémas, CRUD complet, seed
    ├── affectations/             # squelette uniquement
    ├── accounts/                 # squelette uniquement
    └── transactions/             # squelette uniquement
```

`alembic/versions/96eac0cdaed7_create_users_and_roles_tables.py` crée les tables `roles` et `users`. `alembic/env.py` charge la configuration, Base et les modèles rôle/utilisateur. Docker Compose contient les services `db`, `migrate` et `api`.

## Fonctionnalités en place

- `GET /` répond que l'API est démarrée.
- Routes `/roles` : liste paginée, consultation par identifiant et suppression.
- Routes `/users` : liste filtrable/paginée, consultation, création, mise à jour et suppression.
- Modèles SQLAlchemy `Role` et `User`, relation rôle-utilisateurs, email unique, statuts `ACTIF`/`BLOQUE` et rôles `CLIENT`/`GESTIONNAIRE`/`ADMIN`.
- Services utilisateurs contrôlent l'unicité de l'email et l'existence du rôle à la création ; les écritures font commit/rollback.
- Seeders idempotents pour les rôles et trois utilisateurs de démonstration. Comptes de seed : `admin@banking.com`, `ahmed@banking.com`, `mohamed@banking.com` (aucune authentification n'est encore en place).

## Exigences métier importantes (à implémenter)

- Client : consulter ses comptes, dépôts/retraits, virements entre ses comptes, historique filtrable/paginé.
- Gestionnaire : gérer les clients affectés et leurs comptes, bloquer/débloquer les comptes.
- Administrateur : gérer utilisateurs, rôles et affectations ; consulter et filtrer les données.
- Un client a au plus un gestionnaire actif, un compte courant et un compte épargne ; seuls les clients possèdent des comptes.
- Solde initial à zéro ; propriétaire et type de compte immuables ; blocage conserve l'historique.
- Retrait par opération : courant 2 000 MAD, épargne 500 MAD. Plafond journalier : courant 5 000 MAD, épargne 1 000 MAD. Pas de découvert.
- Les montants sont strictement positifs ; comptes bloqués/inactifs et utilisateurs bloqués ne font pas d'opérations ; le solde ne devient jamais négatif.
- Virement : source/destination distinctes, actives, détenues par le même client, solde suffisant ; débit et crédit atomiques ; visible dans l'historique des deux comptes.
- Les transactions financières sont immuables. Les autorisations doivent être vérifiées selon le rôle et la relation gestionnaire-client.

## Écarts et points à surveiller

- Le README documente une architecture cible plus complète (contrats `ABC`, `service_impl`, handlers globaux, dépendances par module, audit) que le code réellement livré ; ne pas supposer ces éléments présents.
- Les suppressions actuelles de rôles et utilisateurs sont physiques (`db.delete`), tandis que les exigences métier privilégient la conservation de l'historique et le blocage/désactivation.
- La pagination du dépôt est `skip`/`limit`, mais le `total` des utilisateurs est calculé sans filtres ; le total des rôles, lui, est filtré. À harmoniser avant de s'appuyer dessus.
- Les exceptions métier sont définies, mais aucun handler global n'est enregistré dans `main.py` ; elles risquent donc de produire des réponses 500.
- `UserUpdate` accepte `statut`, mais le service ne vérifie pas les règles métier associées (par exemple les conséquences du blocage d'un utilisateur).
- Le champ `statut` du modèle SQLAlchemy est annoté par enum Python mais déclaré avec `String`; vérifier le mapping et la sérialisation lors des prochaines évolutions.
- Le README mentionne `.env.example`, tests et diagramme PlantUML. Dans l'inventaire actuel, aucun `.env.example` ni dossier de tests n'a été trouvé ; le diagramme présent est `diagramme de classes.svg`.
- Le README définit les URL d'API en `/api/v1/...`, mais les routers actuels sont montés directement en `/users` et `/roles`.
- Les limites de pagination ne sont pas validées par des contraintes (ex. `limit > 0`) au niveau route/schéma.

## Démarrage et commandes utiles

Variables requises : `DATABASE_URL` dans `.env`. Compose attend aussi `POSTGRES_DB`, `POSTGRES_USER` et `POSTGRES_PASSWORD` pour le service PostgreSQL ; l'URL doit pointer vers le nom de service `db` depuis les conteneurs.

```bash
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

Avec Docker Compose :

```bash
docker compose up --build
docker compose exec api uv run python -m app.core.seeder.run
```

Swagger est servi sur `http://127.0.0.1:8000/docs`. Les tests prévus par le README se lanceraient avec `uv run pytest`, mais aucun test n'existe actuellement dans l'inventaire.

## État Git lors de la rédaction

- Dernier commit : `fb59ac3 feat: términer le crud de user`.
- Commits précédents : CRUD des rôles, modèles rôles/utilisateurs et migration, configuration Docker/environnement/base.
- Modifications locales préexistantes dans `.idea/PythonProject.iml` et `.idea/pythonproject.iml` : préserver.

## Suite logique proposée

1. Clarifier/valider le contrat d'API et les règles d'accès (authentification et autorisations sont nécessaires avant d'exposer les opérations).
2. Implémenter le module d'affectations et sa migration, avec unicité d'une affectation active par client.
3. Implémenter les comptes et leurs contraintes de propriétaire/type/statut.
4. Implémenter dépôts, retraits, virements et historique avec `Decimal`, verrouillage/atomicité SQL et rollback.
5. Ajouter les handlers d'erreurs, uniformiser pagination/filtrage, puis couvrir les règles métier par des tests.
6. Mettre à jour README, exemple d'environnement et diagramme pour refléter le code livré.

Cette séquence est indicative ; suivre en priorité la tâche que l'utilisateur choisit.
