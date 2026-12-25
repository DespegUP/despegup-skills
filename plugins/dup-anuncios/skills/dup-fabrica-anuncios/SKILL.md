---
name: dup-fabrica-anuncios
description: "Fabrica tandas completas de anuncios para Meta con ángulos, formatos y estructuras realmente distintos: campaña 2x5 (dos anuncios por cada nivel de conciencia), biblioteca de 78 ángulos, 64 ganchos y 50 formatos, matriz de piezas con códigos y guiones listos. Úsala siempre que se pida una tanda, ola, batería o lote de anuncios, «dame 10 anuncios», «necesito creatividades nuevas», «variaciones del ganador», «qué ángulos nos faltan», «los anuncios se han quemado», «Meta le da todo el gasto a uno», TOFU/MOFU/BOFU para un lanzamiento o un evergreen, sacar dolores y objeciones de comentarios o reseñas, o decidir qué piezas repetir a partir de resultados. También para un anuncio suelto cuando haya que elegir ángulo. No es para reels orgánicos (dup-guion-reels), ni para montar, auditar o escalar campañas (meta-ads-spain)."
---

# Fábrica de anuncios

Un anuncio se monta con piezas: **ángulo** (qué dices), **gancho, cuerpo y cierre** (cómo lo argumentas) y **formato** (cómo se ve). Meta lee el anuncio para decidir a quién se lo enseña: diez anuncios que dicen lo mismo compiten por la misma persona y el gasto acaba en uno. Por eso el valor de una tanda está en que sus anuncios sean distintos de verdad, no en que cada uno sea brillante.

## Qué modo toca

| Piden | Modo |
| --- | --- |
| Una tanda, ola o campaña nueva | **1. Tanda** |
| Un anuncio suelto o ideas de ángulos | **2. Anuncio suelto** |
| Pegan comentarios, reseñas o testimonios | **3. Voz del cliente** |
| Traen resultados o piden variaciones de un ganador | **4. Iterar** |

Lo deciden sus palabras; no preguntes cuál.

## Antes de escribir: el contexto

1. **Si es un proyecto de DespegUP,** pide el contexto al conector DUP Brain (`contexto_para` con el proyecto y «anuncio»; después, los avatares y la estrategia de publicidad). La Ficha manda sobre todo lo de esta skill: precios, fechas, qué no se puede decir, si la escasez se comunica o no.
2. **Si no hay Brain o no es un proyecto,** completa este briefing con lo que ya haya en la conversación y pregunta en un solo mensaje únicamente lo que falte y no puedas suponer:
   - Producto, precio y **adónde lleva el clic** (registro gratuito, página de venta, llamada).
   - Avatar: qué vive hoy, qué le duele, qué ha probado, qué quiere.
   - Promesa y mecanismo.
   - Pruebas reales: testimonios, casos, cifras, credenciales, garantía.
   - Objeciones principales.
   - Quién sale en cámara y qué se puede grabar.
3. **Mira qué anuncios existen ya** en el proyecto para no repetir ángulo ni formato.

Lo que supongas, márcalo como `[suposición]`. Lo que falte y sea un hecho, `[DATO: …, pendiente]`.

**Voz:** si habla Sergio Fernández, carga también `sergio-fernandez-voz`. Español de España y tuteo, salvo que el mercado sea otro.

## Modo 1 · Tanda

Por defecto, **10 anuncios: 2 por cada nivel de conciencia** (inconsciente, problema, solución, producto, oferta). Equivale a TOFU (4), MOFU (2) y BOFU (4). Si el proyecto pide otro número o reparto, usa ese.

### Paso 1. Mecanismo
Lee `references/metodo.md`. Escribe en dos líneas el mecanismo del problema y el de la solución, con nombre. Sin mecanismo, los anuncios de solución se quedan en promesas que ya hace todo el mundo.

### Paso 2. Selección, y parada
Lee `references/angulos-indice.md` y `references/formatos.md`. Elige ángulos cuyo requisito («Exige») esté cubierto por el briefing y formatos que se puedan producir. En captación gratuita, respeta la columna «Gratis».

Entrega esta tabla y pide el visto bueno antes de escribir guiones, porque corregir un ángulo aquí cuesta una línea y después cuesta un guion entero:

| # | Nivel | Ángulo | Idea en una frase | Formato | Prueba | Objeción |
| --- | --- | --- | --- | --- | --- | --- |

- Ningún ángulo ni formato repetido dentro de la tanda.
- Una prueba y una objeción por anuncio, repartidas: no se sabe cuál convence a cada persona.
- Si alguno depende de una prueba que falta, dilo y ofrece la alternativa.

Si han pedido «hazlo entero» o «sin parar», sigue sin esperar y deja la tabla al principio.

### Paso 3. Piezas
Abre solo los archivos de ángulos que toquen (`references/angulos-problema.md`, `-solucion`, `-producto`, `-oferta`, `-transversales`) y `references/ganchos.md`. Escribe por separado ganchos, cuerpos y cierres, no el anuncio de un tirón: los anuncios completos salen genéricos, las piezas no.

- **Gancho:** lo que se dice (10-12 palabras), lo que se ve y el título fijo en pantalla. El cuerpo tiene que cumplir lo que abre.
- **Cuerpo:** el que pide su nivel (`metodo.md`, apartado 3), con el beneficio en tres capas.
- **Cierre:** qué pasa tras el clic y un estímulo distinto en cada anuncio.
- Los moldes de la biblioteca son andamio. Si una frase valdría para cualquier producto, no está terminada.

### Paso 4. Matriz y comprobación
Guarda la tanda en un JSON con la estructura de `assets/tanda-ejemplo.json` y ejecuta:

```bash
python3 scripts/matriz.py validar tanda.json
```

Comprueba niveles, repeticiones, coherencia entre ángulo y piezas, una prueba y una objeción, y códigos. Corrige los errores y repite. Si no puedes ejecutar código, revisa esos mismos puntos a mano. El ejemplo sirve también como referencia del nivel de concreción de los textos.

**Códigos:** `proyecto-accion-formato-NN-gN`, en minúsculas.
- Acción: `cap` captación, `rea` reactivación, `plc`, `ven` venta.
- Formato: `vid`, `est`, `car`, `ani`, `txt`.
- `-g1` siempre, aunque haya un solo gancho.
- Si el proyecto tiene su propia nomenclatura en el Brain, manda esa. El ángulo, la etapa y las piezas van en la tabla, no en el código. Continúa la numeración existente.
- Los enlaces se piden a la herramienta `enlace` del Brain; nunca se escribe una UTM a mano.

### Paso 5. Entrega
En el chat, salvo que pidan documento. Primero la tabla de la tanda; luego cada anuncio así:

```
### mdp-27-cap-vid-05-g1 · Problema · 08 Dilema
**Formato:** Angelito y diablito · 35 s · lo graba el equipo
**Título en pantalla:** …

| Tiempo | Se ve | Se dice |
| --- | --- | --- |
| 0-3 s | … | … |

**Texto del post:** 3-6 líneas con su cierre
**Titular:** máximo 40 caracteres
**Prueba · objeción:** … · …
**Pendiente:** datos o permisos que faltan (si los hay)
```

En estáticos y carruseles, sustituye la tabla de tiempos por lo indicado en «Piezas sin vídeo» de `formatos.md`. Con tandas largas, entrega por niveles e indica cuántos van. Cierra con lo que hay que grabar, agrupado por persona y lugar.

## Modo 2 · Anuncio suelto

Mismo contexto. Propón 3 ángulos de niveles distintos, cada uno con su gancho y su formato, y recomienda uno con el motivo. Con el elegido, sigue los pasos 3 y 5. Si ya traen ángulo, escríbelo directamente.

## Modo 3 · Voz del cliente

Sigue el apartado 8 de `references/metodo.md`. Entrega la tabla de frases literales ordenada por peso, los 5 dolores y las 5 objeciones principales, y qué ángulos abre cada uno. No generalices con pocos comentarios: di cuántos has leído.

## Modo 4 · Iterar

Lee `references/lectura-datos.md`. Comprueba primero que haya datos suficientes, señala qué pieza falla y qué piezas se repiten, y propone la tanda siguiente.

Para variar un ganador, escribe piezas nuevas de su mismo ángulo y ejecuta:

```bash
python3 scripts/matriz.py multiplicar tanda.json --angulo 5 --formatos 01,28,43 --n 8
```

Solo devuelve combinaciones con dos o más piezas distintas entre sí. Revisa que cada una se lea bien seguida: el orden y los conectores se ajustan a mano. Son reserva para próximas tandas; en un mismo conjunto no conviven dos versiones de lo mismo.

## Líneas que no se cruzan

- **Nada inventado:** ni testimonios, ni cifras, ni historias en primera persona, ni estudios, ni avales. Las cifras de los moldes son huecos. Un cliente que graba un guion dice solo lo que es verdad.
- **Urgencia y escasez reales,** o no van.
- **No señalar al espectador por un rasgo sensible** (deudas, salud, ruptura, religión, orientación). Meta rechaza «¿Estás endeudado?». Se habla de la situación o en tercera persona: «Hay quien cobra el 30 y el 20 ya no tiene».
- **Finanzas y salud:** sin promesas de rentabilidad, ganancias ni curas, ni antes/después corporales.
- **Enemigo común y comparaciones:** categorías y prácticas, no empresas o personas con nombre.
- **La cuenta no se toca:** esta skill escribe anuncios. Publicar, apagar o mover presupuesto lo decide la persona.

## Antes de entregar

1. ¿Podrían dos anuncios de la tanda intercambiarse el cuerpo sin que se note? Entonces son el mismo: cambia uno.
2. ¿El anuncio de problema salta al producto sin pasar por la solución?
3. ¿Parece un anuncio en el primer segundo? Cambia el formato o la apertura.
4. ¿Cada dato sale del briefing o del Brain?
5. ¿Se puede producir con lo que hay?
