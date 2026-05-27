# Registre d'entrada i sortida

Aplicacio web Flask per gestionar registres d'entrada i, mes endavant, registres de sortida.

## Stack

- Python + Flask
- SQLAlchemy + Flask-Migrate
- PostgreSQL amb Docker Compose
- Jinja templates + Bootstrap

## Posada en marxa local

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

5. Executar Flask:

```powershell
flask run
```

## Estat actual

- Estructura base Flask creada.
- Pagina inicial amb opcions `Registre Entrada` i `Registre Sortida`.
- CRUD inicial de registre d'entrada implementat a nivell de rutes i plantilles.
- Pantalla placeholder de registre de sortida.
- Models `EntryRegistry` i `EntryRegistryCounter` preparats.

El seguent pas es inicialitzar migracions i crear les primeres taules a PostgreSQL quan Python estigui disponible al terminal.
