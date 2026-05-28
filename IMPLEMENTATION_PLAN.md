# Pla d'implementacio

## Objectiu del projecte

Aplicacio web interna per gestionar registres d'entrada i de sortida amb formularis, numeracio automatica, persistencia en base de dades i operacions CRUD.

## Stack inicial

- Backend: Python + Flask
- ORM: SQLAlchemy
- Migracions: Flask-Migrate / Alembic
- Base de dades: PostgreSQL
- Infraestructura local: Docker Compose per PostgreSQL
- Frontend: Jinja templates + Bootstrap
- Formularis: Flask-WTF o formularis HTML validats al backend
- Configuracio: variables d'entorn amb `.env`

## Pantalles inicials

1. Pagina principal
   - Opcio clicable `Registre Entrada`
   - Opcio clicable `Registre Sortida`

2. Registre d'entrada
   - Formulari de creacio
   - Llistat de registres
   - Detall d'un registre
   - Edicio
   - Anul.lacio

3. Registre de sortida
   - Formulari de creacio
   - Llistat de registres
   - Detall d'un registre
   - Edicio
   - Anul.lacio

## Registre d'entrada

Camps inicials:

- Numero de registre unic amb format `1/26`, `2/26`, etc.
- Data automatica del dia de creacio
- Remitent
- Motiu

Regles:

- El numero ha de ser unic.
- El comptador s'ha de reiniciar cada any.
- L'any del codi es guarda amb dos digits.
- La creacio del numero s'ha de fer de forma segura a nivell de base de dades per evitar duplicats si hi ha mes d'un usuari treballant alhora.

## Registre de sortida

Camps previstos:

- Numero de registre
- Data
- Remitent
- Destinatari
- Motiu

La implementacio funcional usa numeracio anual independent del registre d'entrada.

## Model de dades inicial previst

Taula per registres d'entrada:

- `id`
- `number`
- `year`
- `registry_code`
- `date`
- `sender`
- `reason`
- `created_at`
- `updated_at`

Restriccions recomanades:

- Unicitat sobre `registry_code`
- Unicitat sobre `number` + `year`
- Camps obligatoris per `sender` i `reason`

Taula per registres de sortida:

- `id`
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

Restriccions recomanades:

- Unicitat sobre `registry_code`
- Unicitat sobre `number` + `year`
- Camps obligatoris per `sender`, `recipient` i `reason`

## Ordre recomanat de treball

1. Crear estructura base del projecte Flask.
2. Afegir Docker Compose amb PostgreSQL.
3. Configurar SQLAlchemy, Flask-Migrate i variables d'entorn.
4. Crear model de registre d'entrada.
5. Crear primera migracio de base de dades.
6. Implementar pagina principal amb dues opcions.
7. Implementar formulari de creacio de registre d'entrada.
8. Implementar generacio segura del numero de registre.
9. Implementar llistat i detall de registres d'entrada.
10. Implementar edicio i eliminacio.
11. Afegir validacions i missatges d'error.
12. Afegir tests basics per numeracio i CRUD.
13. Implementar registre de sortida complet.

## Decisions importants

- Comencem per Docker + estructura Flask alhora, per tenir una base executable des del principi.
- No implementem LDAP ara, pero deixem l'autenticacio com a fase futura.
- No compliquem el frontend amb una SPA; Jinja i Bootstrap son suficients per aquesta primera versio.
- Evitem solucions manuals per la numeracio; ha de ser consistent i segura.

## Fases futures

- Autenticacio d'usuaris.
- Integracio LDAP.
- Permisos per rols.
- Exportacio a PDF.
- Auditoria de canvis.
