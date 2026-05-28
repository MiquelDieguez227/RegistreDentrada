# Registre d'entrada i sortida

Aplicacio web Flask per gestionar registres d'entrada i registres de sortida.

## Estat

Els registres d'entrada i sortida ja inclouen:

- Alta, llistat, detall i edicio.
- Numeracio anual automatica, independent per tipus de registre i segura amb PostgreSQL.
- Cerca, filtres i paginacio.
- Anul.lacio amb motiu en lloc d'eliminacio definitiva.
- Exportacio Excel.
- Impressio del detall.
- Proteccio CSRF.
- Tests automatitzats.

## Stack

- Python + Flask
- SQLAlchemy + Flask-Migrate
- PostgreSQL amb Docker Compose
- Jinja templates + Bootstrap
- Pytest

## Posada En Marxa Rapida

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
docker compose up -d
flask db upgrade
flask run
```

Obrir:

```text
http://127.0.0.1:5000
```

## Tests

```powershell
pytest
```

## Documentacio

- [Configuracio i posada en marxa](docs/CONFIGURACIÓ.md)
- [Guia d'usuari](docs/USUARI.md)
- [Guia de desenvolupament](docs/DESENVOLUPAMENT.md)
- [Decisions del projecte](docs/DECISIONS.md)
- [Pla d'implementacio](IMPLEMENTATION_PLAN.md)
- [Progres actual](PROGRESS.md)
