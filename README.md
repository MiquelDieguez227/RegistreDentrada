# Registre d'entrada i sortida

Aplicacio web Flask per gestionar registres d'entrada i, mes endavant, registres de sortida.

## Stack

- Python + Flask
- SQLAlchemy + Flask-Migrate
- PostgreSQL amb Docker Compose
- Jinja templates + Bootstrap
- Pytest per tests automatitzats

## Posada en marxa local

Guia completa per preparar un PC nou: [`docs/CONFIGURACIÓ.md`](docs/CONFIGURACIÓ.md).

1. Crear entorn virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Instal.lar dependencies:

```powershell
pip install -r requirements.txt
```

3. Crear fitxer d'entorn:

```powershell
Copy-Item .env.example .env
```

4. Quan Docker estigui instal.lat, aixecar PostgreSQL:

```powershell
docker compose up -d
```

5. Aplicar migracions si es una base de dades nova:

```powershell
flask db upgrade
```

6. Executar Flask:

```powershell
flask run
```

## Tests

Executar la suite automatitzada:

```powershell
pytest
```

Els tests fan servir SQLite en memoria i no necessiten PostgreSQL.

## Estructura

```text
app/
  entry_registry/
    routes.py
  main/
    routes.py
  output_registry/
    routes.py
  templates/
  static/
  __init__.py
  extensions.py
  models.py
tests/
  conftest.py
  test_entry_registry.py
```

## Estat actual

- Estructura base Flask creada.
- Pagina inicial amb opcions `Registre Entrada` i `Registre Sortida`.
- CRUD inicial de registre d'entrada implementat a nivell de rutes i plantilles.
- Cerca, filtres i paginacio al llistat de registre d'entrada.
- Anul.lacio de registres amb motiu en lloc d'eliminacio definitiva.
- Modal Bootstrap per confirmar anul.lacions.
- Exportacio CSV del llistat respectant els filtres aplicats.
- Exportacio Excel `.xlsx` amb columnes formatades.
- Impressio del detall d'un registre.
- Proteccio CSRF als formularis.
- Indexos de base de dades per millorar filtres i llistats.
- Detall del registre amb data de creacio, modificacio i anul.lacio si aplica.
- Pantalla placeholder de registre de sortida.
- Models `EntryRegistry` i `EntryRegistryCounter` preparats.
- Rutes separades en blueprints per domini.
- Tests basics del registre d'entrada afegits.

El seguent pas es validar manualment filtres, paginacio, exportacions, impressio i anul.lacio al navegador.
