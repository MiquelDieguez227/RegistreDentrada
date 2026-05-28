# Guia d'usuari

Guia rapida per utilitzar els registres d'entrada i sortida des del navegador.

## Accedir a l'aplicacio

Obrir l'aplicacio al navegador i seleccionar `Registre Entrada` o `Registre Sortida`.

En entorn local:

```text
http://127.0.0.1:5000
```

## Crear un registre d'entrada

1. Entrar a `Registre Entrada`.
2. Fer clic a `Nou registre`.
3. Revisar el numero i la data proposats.
4. Omplir `Remitent`.
5. Omplir `Motiu`.
6. Fer clic a `Guardar`.

El numero de registre es genera automaticament i no es pot modificar manualment.

Validacions principals:

- `Remitent`: minim 2 caracters i maxim 255.
- `Motiu`: minim 3 caracters i maxim 2000.

## Numeracio

El format actual es:

```text
1/26, 2/26, 3/26...
```

El primer numero es el comptador anual i els dos digits finals indiquen l'any.

El comptador es reinicia cada any.

## Llistat de registres

El llistat mostra registres d'entrada paginats.

Per defecte nomes mostra registres actius.

Cada pagina carrega 25 registres per evitar que la pantalla vagi lenta quan hi hagi molts registres.

## Cerca i filtres

Es pot filtrar per:

- Numero
- Remitent
- Motiu
- Estat
- Data des de
- Data fins

Els estats disponibles son:

- `Actius`: registres no anul.lats.
- `Anul.lats`: registres anul.lats.
- `Tots`: actius i anul.lats.

Per treure filtres, fer clic a `Netejar`.

Si s'utilitza rang de dates, la data inicial no pot ser posterior a la data final.

## Veure detall

Al llistat, fer clic a `Veure`.

El detall mostra:

- Numero de registre
- Data
- Remitent
- Motiu
- Data de creacio
- Data de modificacio, nomes si el registre s'ha modificat
- Estat
- Informacio d'anul.lacio, si aplica

## Editar un registre

1. Entrar al detall del registre.
2. Fer clic a `Editar`.
3. Modificar `Remitent` o `Motiu`.
4. Fer clic a `Guardar`.

El numero i la data del registre no es poden modificar.

Si no hi ha canvis reals, el sistema no marca el registre com modificat.

Els registres anul.lats no es poden editar.

## Anul.lar un registre

Els registres no s'eliminen definitivament. S'anul.len.

1. Entrar al detall del registre.
2. Fer clic a `Anul.lar registre`.
3. Escriure el motiu de l'anul.lacio.
4. Confirmar l'anul.lacio al modal.

El motiu d'anul.lacio ha de tenir entre 3 i 1000 caracters.

Quan un registre queda anul.lat:

- Continua existint a la base de dades.
- El seu numero no es reutilitza.
- Ja no es pot editar.
- Es pot consultar filtrant per `Anul.lats` o `Tots`.

## Exportar Excel

Al llistat, fer clic a `Exportar Excel`.

L'exportacio respecta els filtres aplicats. Si filtres per remitent o per dates, l'Excel nomes incloura aquests resultats.

El fitxer Excel inclou:

- Numero
- Data
- Estat
- Remitent
- Motiu
- Hora de creacio
- Modificat
- Anul.lat
- Motiu anul.lacio

El numero de registre s'exporta com a text per evitar que Excel el converteixi en data.

## Imprimir un registre

Al detall del registre, fer clic a `Imprimir`.

La impressio amaga navegacio, botons i formularis per mostrar nomes la informacio del registre.

## Registre de sortida

El registre de sortida funciona igual que el registre d'entrada, pero afegeix el camp `Destinatari`.

## Crear un registre de sortida

1. Entrar a `Registre Sortida`.
2. Fer clic a `Nou registre`.
3. Revisar el numero i la data proposats.
4. Omplir `Remitent`.
5. Omplir `Destinatari`.
6. Omplir `Motiu`.
7. Fer clic a `Guardar`.

El numero de registre de sortida es independent del numero de registre d'entrada.

Validacions principals:

- `Remitent`: minim 2 caracters i maxim 255.
- `Destinatari`: minim 2 caracters i maxim 255.
- `Motiu`: minim 3 caracters i maxim 2000.

El registre de sortida permet:

- Llistat paginat.
- Cerca i filtres per numero, remitent, destinatari, motiu, estat i dates.
- Detall.
- Edicio mentre el registre estigui actiu.
- Anul.lacio amb motiu.
- Exportacio Excel respectant filtres.
- Impressio del detall.
