# Posada en marxa en un PC nou

Guia per clonar el repositori i executar l'aplicacio localment des de zero.

## Requisits

- Git
- Python 3.13 o compatible
- Docker Desktop
- Acces a terminal PowerShell

Comprovar versions:

```powershell
git --version
python --version
docker --version
docker compose version
```

Si `python --version` no funciona, provar:

```powershell
py --version
```

## 1. Clonar el repositori

```powershell
git clone <URL_DEL_REPOSITORI>
cd RegistreDentrada
```

## 2. Crear i activar l'entorn virtual

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Si s'utilitza el launcher de Windows:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Quan l'entorn esta activat, la terminal hauria de mostrar `(.venv)` al principi de la linia.

## 3. Instal.lar dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 4. Crear el fitxer d'entorn

```powershell
Copy-Item .env.example .env
```

El fitxer `.env` local no s'ha de pujar a Git. Per defecte ja apunta al PostgreSQL de `docker-compose.yml`:

```text
DATABASE_URL=postgresql+psycopg://registre:registre@localhost:5432/registre_entrada
```

## 5. Aixecar PostgreSQL

```powershell
docker compose up -d
```

Comprovar que el servei esta actiu:

```powershell
docker compose ps
```

## 6. Aplicar migracions

Si el repositori ja porta la carpeta `migrations/`, nomes cal aplicar-les:

```powershell
flask db upgrade
```

Si en algun moment el repositori no tingues migracions creades, el flux seria:

```powershell
flask db init
flask db migrate -m "create entry registry tables"
flask db upgrade
```

## 7. Executar l'aplicacio

```powershell
flask run
```

Obrir al navegador:

```text
http://127.0.0.1:5000
```

## 8. Executar tests

```powershell
pytest
```

Els tests fan servir SQLite en memoria i no necessiten Docker ni PostgreSQL.

### Test opcional de concurrencia amb PostgreSQL

La suite inclou un test d'integracio per comprovar que PostgreSQL no duplica numeros de registre quan hi ha creacions simultanies.

Per seguretat, aquest test nomes s'executa si es defineix una base de dades de test separada. No facis servir la base de dades real de treball, perque el test crea i elimina taules.

Exemple de variable d'entorn:

```powershell
$env:POSTGRES_TEST_DATABASE_URL="postgresql+psycopg://registre:registre@localhost:5432/registre_entrada_test"
pytest -m integration
```

Si no es defineix `POSTGRES_TEST_DATABASE_URL`, el test queda saltat automaticament.

## Comandes habituals

Aturar PostgreSQL:

```powershell
docker compose down
```

Aturar PostgreSQL i eliminar dades locals:

```powershell
docker compose down -v
```

Crear una nova migracio despres de canviar models:

```powershell
flask db migrate -m "descripcio del canvi"
flask db upgrade
```

Veure estat de Git:

```powershell
git status
```

## Problemes habituals

### Python no es troba

Instal.lar Python i marcar l'opcio `Add python.exe to PATH`, o fer servir `py` en lloc de `python`.

### PowerShell no deixa activar `.venv`

Executar PowerShell com a usuari normal i permetre scripts per a l'usuari actual:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Despres tornar a activar:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Docker no descarrega la imatge

Revisar connexio a internet, obrir Docker Desktop i tornar a provar:

```powershell
docker compose up -d
```

### El port 5432 ja esta ocupat

Hi ha un altre PostgreSQL local o contenidor utilitzant el port. Es pot aturar l'altre servei o canviar el port esquerre a `docker-compose.yml`.

Exemple:

```yaml
ports:
  - "5433:5432"
```

I ajustar `.env`:

```text
DATABASE_URL=postgresql+psycopg://registre:registre@localhost:5433/registre_entrada
```

### Canvis de models pero la base de dades no canvia

Crear i aplicar migracio:

```powershell
flask db migrate -m "descripcio del canvi"
flask db upgrade
```

## Desplegament a produccio (resum)

Per desplegar en produccio, cal activar configuracio estricta i un servidor WSGI.

Variables minimes obligatories:

```text
FLASK_CONFIG=production
SECRET_KEY=<clau-secreta-llarga-i-aleatoria>
DATABASE_URL=postgresql+psycopg://usuari:password@host:5432/nom_bd
APP_TIMEZONE=Europe/Madrid
```

En mode `production`, l'aplicacio falla a l'arrencada si `SECRET_KEY` no esta definida correctament o si falta `DATABASE_URL`.

Exemple d'arrencada amb Gunicorn (Linux):

```bash
gunicorn -w 3 -k gthread --threads 4 -b 0.0.0.0:8000 "run:app"
```

Despres, posar Nginx (o equivalent) al davant com a reverse proxy i mantenir `flask run` nomes per desenvolupament local.
