# Guia de desenvolupament

Document per entendre com esta organitzat el projecte i com continuar desenvolupant-lo.

## Stack

- Python
- Flask
- SQLAlchemy
- Flask-Migrate / Alembic
- PostgreSQL
- Docker Compose
- Jinja templates
- Bootstrap
- Pytest

## Estructura del projecte

```text
app/
  entry_registry/
    routes.py
  main/
    routes.py
  output_registry/
    routes.py
  static/
    css/
      main.css
  templates/
  __init__.py
  extensions.py
  models.py
docs/
migrations/
tests/
config.py
run.py
```

## Application factory

L'aplicacio es crea a `app/__init__.py` amb `create_app()`.

Aixo permet:

- Inicialitzar extensions de forma neta.
- Crear aplicacio amb configuracio de test.
- Separar blueprints.

## Extensions

Les extensions viuen a `app/extensions.py`.

Actualment:

- `db`: SQLAlchemy
- `migrate`: Flask-Migrate
- `csrf`: Flask-WTF CSRF

## Blueprints

Les rutes estan separades per domini:

- `main`: pagina inicial.
- `entry_registry`: registre d'entrada.
- `output_registry`: registre de sortida.

## Models

Els models principals son a `app/models.py`.

### EntryRegistry

Representa un registre d'entrada.

Camps principals:

- `number`
- `year`
- `registry_code`
- `date`
- `sender`
- `reason`
- `is_cancelled`
- `cancelled_at`
- `cancellation_reason`
- `created_at`
- `updated_at`

Restriccions importants:

- `registry_code` unic.
- `number` + `year` unic.

Indexos importants:

- `registry_code`
- `date`
- `sender`
- `is_cancelled`
- `is_cancelled` + `date`

### EntryRegistryCounter

Guarda el comptador anual del registre d'entrada.

Serveix per generar numeros de registre de forma segura.

### OutputRegistry

Representa un registre de sortida.

Camps principals:

- `number`
- `year`
- `registry_code`
- `date`
- `sender`
- `recipient`
- `reason`
- `is_cancelled`
- `cancelled_at`
- `cancellation_reason`
- `created_at`
- `updated_at`

Restriccions importants:

- `registry_code` unic.
- `number` + `year` unic.

Indexos importants:

- `registry_code`
- `date`
- `sender`
- `recipient`
- `is_cancelled`
- `is_cancelled` + `date`

### OutputRegistryCounter

Guarda el comptador anual del registre de sortida.

La numeracio es independent de la numeracio del registre d'entrada.

## Numeracio concurrent

En PostgreSQL, la numeracio d'entrada i sortida usa `INSERT ... ON CONFLICT ... RETURNING`.

Aixo permet incrementar el comptador anual de forma atomica i evita duplicats si dos usuaris creen registres alhora.

En tests normals s'usa SQLite en memoria, amb una implementacio simplificada per poder executar tests rapids sense PostgreSQL.

Hi ha un test d'integracio opcional per validar concurrencia real amb PostgreSQL.

## Formularis i CSRF

La proteccio CSRF esta activada globalment.

Qualsevol formulari `POST` ha d'incloure:

```html
<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
```

En tests, CSRF esta desactivat amb `TestingConfig`.

## Migracions

Quan es canvia un model, cal crear migracio:

```powershell
flask db migrate -m "descripcio del canvi"
flask db upgrade
```

No modificar manualment la base de dades si el canvi ha de quedar versionat.

## Tests

Executar suite normal:

```powershell
pytest
```

La suite normal usa SQLite en memoria.

Test opcional de concurrencia amb PostgreSQL:

```powershell
$env:POSTGRES_TEST_DATABASE_URL="postgresql+psycopg://registre:registre@localhost:5432/registre_entrada_test"
pytest -m integration
```

Aquest test crea i elimina taules. No usar mai una base de dades real de treball.

## Exportacions

La interfície mostra `Exportar Excel` perquè es l'opcio recomanada per usuaris finals.

També existeixen rutes CSV internes:

```text
/registres/entrada/exportar.csv
/registres/sortida/exportar.csv
```

Es manté per compatibilitat futura o integracions, pero no es mostra a la UI.

## Convencio de commits

Els missatges de commit es faran en catala.

Exemples:

```text
Afegeix CSRF indexos i exportacio Excel
Millora la documentacio del projecte
Implementa anul.lacio de registres
```

## Abans de fer commit

Executar:

```powershell
pytest
git diff --check
git status --short
```

Revisar que no s'inclogui `.env`, `.venv` ni fitxers temporals.
