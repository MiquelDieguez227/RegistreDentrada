# Progres del projecte

## Estat actual

L'aplicacio Flask ja te el registre d'entrada i el registre de sortida funcionals amb CRUD, numeracio anual independent, filtres, paginacio, anul.lacio de registres, exportacio CSV i Excel, impressio del detall, CSRF, migracions i tests. L'estructura esta organitzada en blueprints per domini per poder continuar creixent sense concentrar totes les rutes en un sol fitxer.

## Fet fins ara

- Pla general guardat a `IMPLEMENTATION_PLAN.md`.
- Estructura Flask creada amb application factory.
- Extensions preparades a `app/extensions.py`.
- Model inicial `EntryRegistry` creat a `app/models.py`.
- Rutes reorganitzades en blueprints:
  - `app/main/routes.py`
  - `app/entry_registry/routes.py`
  - `app/output_registry/routes.py`
- Plantilles inicials creades:
  - `app/templates/base.html`
  - `app/templates/index.html`
  - `app/templates/entry_registry/index.html`
  - `app/templates/entry_registry/form.html`
  - `app/templates/output_registry/index.html`
  - `app/templates/output_registry/form.html`
  - `app/templates/output_registry/detail.html`
- Estils inicials creats a `app/static/css/main.css`.
- `docker-compose.yml` preparat amb PostgreSQL.
- `.env.example` creat.
- `requirements.txt` creat.
- `README.md` actualitzat amb instruccions locals.
- Llistat de registres d'entrada connectat a `EntryRegistry`.
- Formulari de creacio activat amb validacio backend.
- Detall i edicio de registres d'entrada afegits.
- Missatges flash afegits a la plantilla base.
- Model `EntryRegistryCounter` afegit per gestionar la numeracio anual.
- Generacio atomica del numero anual amb `INSERT ... ON CONFLICT ... RETURNING` de PostgreSQL.
- Anul.lacio de registres amb motiu en lloc d'eliminacio definitiva.
- Modal Bootstrap per confirmar anul.lacions.
- Previsualitzacio no editable del numero i la data al formulari de creacio.
- Cerca i filtres per numero, remitent, motiu, rang de dates i estat.
- Paginacio del llistat de registres d'entrada.
- Exportacio CSV del llistat respectant filtres.
- Exportacio Excel `.xlsx` amb columnes formatades i numero de registre com a text.
- Impressio del detall d'un registre.
- Proteccio CSRF activada als formularis.
- Indexos afegits per data, estat i remitent.
- Validacions suaus afegides per remitent, motiu, motiu d'anul.lacio i rang de dates.
- Visualitzacio de data de creacio, modificacio i anul.lacio al detall.
- Configuracio de tests amb SQLite en memoria.
- Tests basics afegits a `tests/test_entry_registry.py`.
- `pytest` afegit a `requirements.txt`.
- `pyproject.toml` afegit amb configuracio de pytest.
- Guia de posada en marxa en un PC nou afegida a `docs/CONFIGURACIÓ.md`.
- Guia d'usuari afegida a `docs/USUARI.md`.
- Guia de desenvolupament afegida a `docs/DESENVOLUPAMENT.md`.
- Decisions del projecte documentades a `docs/DECISIONS.md`.
- `README.md` simplificat com a porta d'entrada a la documentacio.
- Model `OutputRegistry` i comptador `OutputRegistryCounter` afegits per al registre de sortida.
- Migracio de taules de registre de sortida afegida.
- Registre de sortida implementat amb alta, llistat, detall, edicio, anul.lacio, filtres, paginacio, Excel, CSV intern i impressio.
- Numeracio anual independent per entrada i sortida.
- Tests automatitzats de registre de sortida i test opcional de concurrencia PostgreSQL.

## Bloquejos actuals

- Cap bloqueig tecnic actiu detectat en aquesta sessio.
- Queda pendent validar manualment al navegador filtres, paginacio, exportacions, impressio i anul.lacio d'entrada i sortida.
- Queda pendent revisar la documentacio nova i fer commit si es correcta.

## Seguent pas quan tornem

1. Provar manualment al navegador que filtres, paginacio, exportacions, impressio, detall, edicio i anul.lacio funcionen per entrada i sortida.
2. Revisar la documentacio nova.
3. Fer commit si tot es correcte.
4. Decidir la seguent funcionalitat: autenticacio, exportacio PDF o auditoria de canvis.
