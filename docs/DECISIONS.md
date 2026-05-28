# Decisions del projecte

Registre de decisions importants preses durant el desenvolupament.

## Flask amb Jinja i Bootstrap

S'ha triat Flask amb plantilles Jinja i Bootstrap perquè l'aplicacio es interna, CRUD i formularis.

No cal una SPA per aquesta fase.

## Application factory i blueprints

El projecte usa `create_app()` i blueprints per separar dominis.

Aixo facilita tests, configuracio i creixement futur.

## PostgreSQL com a base principal

PostgreSQL es la base de dades principal perquè necessitem consistencia i operacions atomiques fiables.

Docker Compose facilita tenir una base local igual per desenvolupament.

## Numeracio segura amb comptador anual

El numero de registre es genera amb una taula de comptadors anuals.

En PostgreSQL s'usa `INSERT ... ON CONFLICT ... RETURNING` per evitar duplicats en creacions simultanies.

Es descarten solucions basades en consultar `MAX(number) + 1`, perquè poden duplicar numeros si dos usuaris creen alhora.

## Anul.lar en lloc d'eliminar

Els registres no s'eliminen definitivament.

Es marquen com anul.lats amb motiu i data.

Motiu:

- Mantindre traçabilitat.
- No reutilitzar numeros.
- Evitar perdua accidental d'informacio.

## Registres anul.lats ocults per defecte

El llistat mostra nomes registres actius per defecte.

Els anul.lats es poden consultar amb el filtre d'estat.

## `updated_at` nomes si hi ha canvis

La data de modificacio nomes es guarda i mostra quan hi ha una modificacio real.

Un registre acabat de crear no mostra data de modificacio.

## Dates guardades en UTC i mostrades en hora local

Les dates tecnniques com `created_at`, `updated_at` i `cancelled_at` es guarden internament en UTC.

Quan es mostren a pantalla o s'exporten, es converteixen a la zona horaria configurada amb `APP_TIMEZONE`.

Per defecte s'utilitza `Europe/Madrid`.

## Excel visible i CSV ocult

La UI mostra nomes `Exportar Excel`.

Motiu:

- Es l'opcio mes clara per usuaris finals.
- Manté formats.
- Evita problemes de separadors regionals.
- Evita que Excel converteixi `6/26` en data.

La ruta CSV es manté internament per possibles integracions futures.

## CSRF activat

Els formularis `POST` tenen proteccio CSRF per evitar enviaments no autoritzats des de terceres pagines.

En tests es desactiva per simplificar la suite automatitzada.

## LDAP ajornat

L'autenticacio i LDAP queden per una fase posterior.

Quan s'implementi, s'afegiran camps com:

- `created_by`
- `updated_by`
- `cancelled_by`

La decisio es no bloquejar el CRUD actual fins saber exactament com s'integrara LDAP.

## Registre de sortida funcional

El registre de sortida ha passat de placeholder a funcional.

Fa servir el mateix patró que el registre d'entrada, pero amb taules i comptador anual propis.

La numeracio de sortida es independent de la numeracio d'entrada perquè son llibres de registre diferents.

El camp addicional especific del registre de sortida es `recipient` / `Destinatari`.

## Tests de concurrencia opcionals

La suite normal no depen de PostgreSQL.

Els tests de concurrencia real amb PostgreSQL queden com a integracio opcional perquè necessiten una base de dades separada i poden eliminar taules.
