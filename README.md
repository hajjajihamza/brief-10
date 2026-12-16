# Digital Banking Management System (DBMS)

API REST de gestion bancaire développée pour **FinBank Solutions** avec Python, FastAPI, Pydantic 2, SQLAlchemy 2 et PostgreSQL.

Le système centralise la gestion des utilisateurs, des affectations client–gestionnaire, des comptes bancaires et des opérations financières. Il garantit la cohérence des soldes, l'application des règles métier et la traçabilité des transactions.

---

## 1. Fonctionnalités

### Client
- Consulter ses comptes et leurs soldes.
- Effectuer des dépôts et des retraits selon les règles de son compte.
- Effectuer des virements entre ses comptes courant et épargne.
- Consulter son historique de transactions.
- Filtrer et paginer les transactions par type, période et montant.

### Gestionnaire
- Consulter les clients qui lui sont affectés.
- Consulter et modifier les informations de ses clients affectés.
- Créer un compte courant ou épargne pour un client affecté.
- Bloquer ou débloquer un compte.
- Consulter les comptes et les transactions de ses clients.
- Rechercher un client ou un compte par nom, email ou numéro.

### Administrateur
- Créer les clients et les gestionnaires.
- Affecter ou réaffecter un client à un gestionnaire.
- Consulter les utilisateurs, comptes et transactions.
- Bloquer ou débloquer un utilisateur.
- Rechercher, filtrer et paginer les données.

---

## 2. Technologies

| Technologie | Utilisation |
|---|---|
| Python | Langage principal |
| FastAPI | Création de l'API REST |
| Pydantic 2 | Validation et sérialisation des données |
| SQLAlchemy 2 | ORM et accès à la base de données |
| PostgreSQL | Base de données relationnelle |
| Alembic | Gestion des migrations |
| pydantic-settings | Chargement de la configuration depuis `.env` |
| uv | Gestion du projet et des dépendances |
| logging | Journalisation technique |
| Swagger / OpenAPI | Documentation et test de l'API |
| PlantUML | Diagramme de classes |
| Git / GitHub | Gestion du code source |
| Jira | Suivi des tâches |

---

## 3. Architecture du projet

Le projet suit une architecture **monolithe modulaire par fonctionnalité**. Chaque module possède ses propres modèles, schémas, repositories, services, exceptions et routes.

Le flux de traitement est le suivant :

```text
Client HTTP
    |
    v
Router
    |
    v
Service (contrat ABC)
    |
    v
Service Impl (règles métier)
    |
    v
Repository
    |
    v
PostgreSQL
```

Les modules communiquent entre eux par leurs **services**, jamais directement par leurs repositories.

### Structure proposée

```text
dbms/
├── app/
│   ├── main.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── exceptions.py
│   │   ├── exception_handlers.py
│   │   ├── logging_config.py
│   │   └── dependencies.py
│   │
│   ├── modules/
│   │   ├── users/
│   │   │   ├── models.py
│   │   │   ├── schemas.py
│   │   │   ├── mapper.py
│   │   │   ├── repository.py
│   │   │   ├── service.py
│   │   │   ├── service_impl.py
│   │   │   ├── exceptions.py
│   │   │   ├── dependencies.py
│   │   │   └── router.py
│   │   │
│   │   ├── roles/
│   │   ├── assignments/
│   │   ├── accounts/
│   │   ├── transactions/
│   │   └── audit/
│   │
│   └── ...
│
├── alembic/
│   ├── versions/
│   └── env.py
│
├── tests/
├── .env.example
├── .gitignore
├── alembic.ini
├── pyproject.toml
└── README.md
```

Chaque module métier reprend la structure indiquée pour `users/`. Les modules `roles/` et `audit/` peuvent être adaptés à leurs responsabilités si nécessaire.

### Responsabilités des couches

- **Router :** définit les endpoints HTTP, reçoit les requêtes et appelle les services.
- **Service :** définit le contrat abstrait avec `ABC` et `@abstractmethod`.
- **Service Impl :** implémente les contrats et contient les règles métier.
- **Repository :** réalise les opérations de lecture et d'écriture en base de données.
- **Schemas :** définit les schémas Pydantic d'entrée et de sortie.
- **Mapper :** convertit explicitement les modèles SQLAlchemy en schémas Pydantic.
- **Exceptions :** regroupe les exceptions métier propres au module.
- **Dependencies :** construit et injecte les objets nécessaires avec `Depends()`.

La session SQLAlchemy, les repositories et les services sont construits par requête via les dépendances FastAPI.

---

## 4. Modèle métier

| Entité | Attributs principaux |
|---|---|
| Role | id, nom |
| User | id, nom, prénom, email, statut, id_role |
| Affectation | id, idclient, idgestionnaire, date_affectation |
| Compte | id, numerocompte, solde, typecompte, statut, dateouverture, iduser |
| Transaction | id, type, montant, date, motif |
| Depot | idtransaction, idcompte |
| Retrait | idtransaction, idcompte |
| Virement | idtransaction, idcomptesource, idcompte_destination |
| AuditLog (bonus) | id, iduser, action, entite, identite, details, date |

### Relations et contraintes principales

- Un utilisateur possède un seul rôle.
- Un email est unique.
- Un client possède au maximum un gestionnaire actif.
- Un gestionnaire peut avoir plusieurs clients.
- Seuls les clients possèdent des comptes.
- Un client possède au maximum un compte courant et un compte épargne.
- Un numéro de compte est unique et généré automatiquement.
- Le solde initial d'un compte est égal à zéro.
- Le propriétaire et le type d'un compte ne sont pas modifiables.
- Le blocage d'un utilisateur ou d'un compte conserve l'historique.

---

## 5. Règles métier financières

### Types de comptes et plafonds de retrait

| Règle | Compte courant | Compte épargne |
|---|---:|---:|
| Retrait maximum par opération | 2 000 MAD | 500 MAD |
| Cumul maximum des retraits par jour | 5 000 MAD | 1 000 MAD |
| Découvert autorisé | Non | Non |

Seuls les retraits sont pris en compte dans le cumul journalier. Les règles doivent être centralisées dans le code métier, et non dispersées dans les routes.

### Dépôts et retraits

- Le montant doit être strictement positif.
- Un compte bloqué ne peut effectuer ni recevoir d'opération.
- Le solde ne doit jamais devenir négatif.
- Les plafonds de retrait par opération et par jour doivent être respectés.
- Le solde ne peut être modifié que par une opération financière.

### Virements

- Les deux comptes doivent être actifs.
- Le compte source et le compte destination doivent être distincts.
- Les deux comptes doivent appartenir au même client.
- Le compte source doit disposer d'un solde suffisant.
- Le virement doit apparaître dans l'historique des deux comptes.

### Atomicité et intégrité

Chaque opération financière doit être exécutée dans une transaction SQLAlchemy. En cas d'erreur, un `rollback` doit annuler toutes les modifications. Un virement ne doit jamais débiter le compte source sans créditer le compte destination, ou inversement.

Les transactions enregistrées ne peuvent être ni modifiées ni supprimées.

---

## 6. Installation

### Prérequis

- Python compatible avec les dépendances du projet.
- `uv`.
- PostgreSQL.
- Git.

Vérifier les installations :

```bash
python --version
uv --version
psql --version
git --version
```

### Récupérer le projet

```bash
git clone <URL_DU_DEPOT>
cd dbms
```

Remplacer `<URL_DU_DEPOT>` par l'URL réelle du dépôt Git.

### Installer les dépendances

Si le dépôt contient déjà `pyproject.toml` et `uv.lock` :

```bash
uv sync
```

Pour initialiser un nouveau projet avec `uv` :

```bash
uv init
```

Installer les dépendances principales :

```bash
uv add fastapi "uvicorn[standard]" sqlalchemy "psycopg[binary]" \
  pydantic pydantic-settings alembic
```

Dépendances de développement recommandées :

```bash
uv add --dev pytest httpx ruff
```

> Si les dépendances sont déjà déclarées dans `pyproject.toml`, utiliser `uv sync` plutôt que de les ajouter une deuxième fois.

---

## 7. Configuration de l'environnement

Créer une base de données PostgreSQL, par exemple :

```sql
CREATE DATABASE dbms_db;
```

Créer le fichier `.env` à la racine du projet à partir du modèle :

```bash
cp .env.example .env
```

Exemple de contenu pour `.env.example` :

```env
APP_NAME=Digital Banking Management System
APP_ENV=development
DEBUG=true

DATABASE_URL=postgresql+psycopg://postgres:password@localhost:5432/dbms_db

LOG_LEVEL=INFO
```

Adapter les identifiants PostgreSQL à l'environnement local.

**Important :** le fichier `.env` contient des informations de configuration privées. Il ne doit pas être versionné dans Git. Seul `.env.example`, sans secret réel, doit être partagé.

---

## 8. Migrations de base de données avec Alembic

Initialiser Alembic si ce n'est pas déjà fait :

```bash
uv run alembic init alembic
```

Configurer `alembic/env.py` pour récupérer les métadonnées des modèles SQLAlchemy et utiliser l'URL de connexion chargée depuis `.env`.

Créer une migration après la définition ou la modification des modèles :

```bash
uv run alembic revision --autogenerate -m "create initial schema"
```

Appliquer les migrations :

```bash
uv run alembic upgrade head
```

Afficher la version actuelle :

```bash
uv run alembic current
```

Consulter l'historique des migrations :

```bash
uv run alembic history
```

Revenir à la migration précédente :

```bash
uv run alembic downgrade -1
```

Les fichiers de migration doivent être vérifiés avant application et versionnés dans Git. L'URL de la base de données doit être chargée depuis la configuration `.env`, et non dupliquée en dur dans le code.

---

## 9. Lancement de l'application

Démarrer le serveur FastAPI en mode développement :

```bash
uv run uvicorn app.main:app --reload
```

Si le package `app` est situé dans un autre répertoire, adapter le chemin d'importation.

L'API est accessible par défaut à l'adresse :

```text
http://127.0.0.1:8000
```

### Documentation Swagger

```text
http://127.0.0.1:8000/docs
```

### Documentation OpenAPI alternative

```text
http://127.0.0.1:8000/redoc
```

Swagger permet de consulter les endpoints, leurs paramètres, les schémas de requête et de réponse, et de tester les opérations de l'API.

---

## 10. Conventions de conception de l'API

Les routes ci-dessous constituent une proposition d'organisation REST. Elles doivent être alignées sur les modules réellement implémentés.

| Ressource | Exemples d'endpoints |
|---|---|
| Utilisateurs | `GET /api/v1/users`, `POST /api/v1/users`, `GET /api/v1/users/{user_id}` |
| Affectations | `POST /api/v1/assignments`, `PUT /api/v1/assignments/{assignment_id}` |
| Comptes | `GET /api/v1/accounts`, `POST /api/v1/accounts`, `GET /api/v1/accounts/{account_id}` |
| Opérations | `POST /api/v1/accounts/{account_id}/deposits`, `POST /api/v1/accounts/{account_id}/withdrawals` |
| Virements | `POST /api/v1/transfers` |
| Transactions | `GET /api/v1/transactions`, `GET /api/v1/transactions/{transaction_id}` |

Les listes importantes doivent proposer une pagination cohérente, la recherche, le filtrage et le tri lorsque cela est pertinent.

Exemple de paramètres de pagination et de filtrage :

```text
GET /api/v1/transactions?page=1&page_size=20&type=DEPOT
GET /api/v1/transactions?start_date=2026-12-14&end_date=2026-12-18
GET /api/v1/users?search=hamza&page=1&page_size=10
```

Le format de réponse paginée doit être uniforme dans toute l'API. Les opérations financières doivent utiliser `Decimal` pour les montants, jamais `float`.

---

## 11. Gestion des exceptions et des logs

Une classe principale `DBMSException` doit servir de base aux exceptions métier. Chaque module peut définir ses propres exceptions en conservant une hiérarchie cohérente.

Les services lèvent les exceptions. Les handlers globaux, regroupés dans `exception_handlers.py`, les convertissent en réponses HTTP standardisées.

Principes à respecter :

- Utiliser des codes HTTP adaptés à la nature de l'erreur.
- Retourner des messages compréhensibles et explicites pour les erreurs métier.
- Ne pas exposer les détails techniques ou les informations sensibles au client.
- Enregistrer les erreurs techniques dans les logs.
- Configurer le niveau de log via l'environnement.

---

## 12. Tests

Lancer les tests avec :

```bash
uv run pytest
```

Exécuter les tests avec une sortie détaillée :

```bash
uv run pytest -v
```

### Scénarios essentiels à vérifier

- Création d'un utilisateur avec un email unique.
- Refus d'un email déjà utilisé.
- Affectation d'un client à un gestionnaire actif.
- Refus d'une affectation vers un gestionnaire bloqué.
- Respect de la limite d'un compte courant et d'un compte épargne par client.
- Refus d'une opération avec un montant nul ou négatif.
- Refus d'un retrait supérieur au plafond par opération.
- Refus d'un retrait dépassant le plafond journalier.
- Refus d'un retrait lorsque le solde est insuffisant.
- Refus d'une opération sur un compte bloqué ou appartenant à un utilisateur bloqué.
- Refus d'un virement vers un compte appartenant à un autre client.
- Vérification du rollback en cas d'échec d'un virement.
- Vérification de la visibilité du virement dans l'historique des deux comptes.
- Vérification des permissions propres à chaque rôle.
- Vérification des filtres et de la pagination.

---

## 13. Journal d'audit (bonus)

Le journal d'audit permet de conserver une trace des actions sensibles.

Structure proposée :

```text
AuditLog
├── id
├── iduser
├── action
├── entite
├── identite
├── details
└── date
```

Actions à tracer automatiquement :

- Création ou modification d'un utilisateur.
- Affectation ou réaffectation d'un client.
- Création d'un compte.
- Blocage ou déblocage d'un utilisateur.
- Blocage ou déblocage d'un compte.

Le journal d'audit est distinct de l'historique des transactions financières.

---

## 14. Qualité du code et Git

Respecter les principes suivants :

- Appliquer les principes SOLID et la programmation orientée objet.
- Utiliser les classes abstraites `ABC` pour les contrats de services.
- Injecter les dépendances avec `Depends()`.
- Ne pas placer les règles métier dans les routers.
- Ne pas faire communiquer les modules directement par leurs repositories.
- Utiliser des schémas Pydantic pour les entrées et sorties.
- Utiliser un mapping explicite dans `mapper.py`.
- Utiliser `Decimal` pour les montants.
- Garder les transactions financières atomiques.
- Ne jamais versionner `.env`, les mots de passe ou les secrets.

Exemples de messages de commit :

```bash
git add .
git commit -m "chore: initialize FastAPI project structure"
git commit -m "feat: add user and role management"
git commit -m "feat: implement client manager assignments"
git commit -m "feat: add current and savings accounts"
git commit -m "feat: implement deposits withdrawals and transfers"
git commit -m "test: cover financial business rules"
git commit -m "docs: add project documentation"
```

Les commits doivent être réguliers, cohérents et décrire précisément les changements réalisés.

---

## 15. Livrables du projet

- [ ] Dépôt Git/GitHub avec un historique de commits cohérent.
- [ ] `README.md` : présentation, installation, configuration, lancement et commandes Alembic.
- [ ] `.env.example` sans informations sensibles.
- [ ] Dossier `alembic/` avec les migrations versionnées.
- [ ] Diagramme de classes PlantUML conforme au modèle métier.
- [ ] API REST documentée et testable via Swagger (`/docs`).
- [ ] Projet organisé selon l'architecture modulaire demandée.
- [ ] Jira : tâches et suivi de l'avancement.

---

## 16. Planning du projet

| Date | Objectifs |
|---|---|
| 14/12/2026 | Analyse, modélisation, architecture et initialisation du projet |
| 15/12/2026 | Configuration technique, base de données et début de la gestion des utilisateurs |
| 16/12/2026 | Utilisateurs, rôles, affectations et comptes |
| 17/12/2026 | Règles métier, dépôts, retraits, virements et atomicité |
| 18/12/2026 | Tests, documentation, vérification des livrables et soutenance |

---

## 17. Modalités d'évaluation

La soutenance est organisée en quatre parties :

| Partie | Durée |
|---|---:|
| Démonstration des fonctionnalités | 10 minutes |
| Explication du code, de l'organisation et de la modélisation | 10 minutes |
| Mise en situation | 10 minutes |
| Questions / réponses sur les savoirs | 5 minutes |
| **Total** | **35 minutes** |

L'objectif est de démontrer le fonctionnement de l'application, la cohérence de l'architecture, la maîtrise des règles métier et la fiabilité des opérations financières.

---

**Projet :** Digital Banking Management System (DBMS)  
**Entreprise cliente :** FinBank Solutions  
**Période :** du 14/12/2026 au 18/12/2026

docker compose exec api uv run python -m app.core.seeder.run
