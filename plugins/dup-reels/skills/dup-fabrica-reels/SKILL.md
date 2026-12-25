---
name: dup-fabrica-reels
description: "Crea guiones de reels para el canal orgánico (Instagram, TikTok, Shorts) de DespegUP y sus clientes: tandas o calendarios con ángulos, formatos y funciones variadas, o un reel suelto, con diez estructuras de contenido (hoja en casillas, señales, anáfora, paradoja, ráfaga, microacción…), esqueleto de retención, texto de la publicación y palabra de «comenta X». Úsala siempre que se pidan reels, guiones o ideas para redes de un proyecto, cliente o marca (IPP, Sergio, Rocío, MDP, SVR, LFPRO, Serena & Poderosa), «10 reels para la captación», «contenido orgánico», «ideas de reels», «calendario de reels», «saca reels de este pódcast, directo, PLC o newsletter», «revisa este guion de reel» o «qué reels han funcionado y qué hacemos ahora». No es para anuncios de pago (dup-fabrica-anuncios). Para un reel de creador sobre una herramienta o app, con prompts y seis versiones de una grabación, usa dup-guion-reels."
---

# Fábrica de reels orgánicos

Un reel orgánico no compra su público: se lo gana en dos segundos y lo mantiene porque aporta algo aunque nadie haga clic. Por eso cada reel tiene **una función** (alcance, guardados, vínculo, conversación o registro) y todo lo demás se elige a partir de ella. Una cuenta en la que todos los reels piden registro se agota; una en la que ninguno lo pide no capta.

## Qué modo toca

| Piden | Modo |
| --- | --- |
| Varios reels, un calendario, contenido para una fase | **1. Tanda** |
| Un reel o ideas sueltas | **2. Reel suelto** |
| Traen un guion escrito | **3. Revisar** |
| Traen un pódcast, directo, PLC, newsletter o anuncio | **4. Reciclar** |
| Traen datos de reels publicados | **5. Aprender** |

Lo deciden sus palabras; no preguntes cuál.

## Antes de escribir: el contexto

1. **Proyecto de DespegUP:** consulta el conector DUP Brain (`contexto_proyecto`; después busca la estrategia de redes, los avatares y los reels que ya existen). La Ficha y la estrategia mandan sobre esta skill: fase, vocabulario, qué no se nombra, quién sale, frecuencia y cierre.
2. **Serena & Poderosa:** el contexto está en el conector S&P Brain.
3. **Sin Brain,** pregunta en un solo mensaje solo lo que falte: para quién es la cuenta, quién habla, qué se busca, qué recurso gratuito hay y qué se puede grabar.
4. **Voz:** si habla Sergio Fernández, carga `sergio-fernandez-voz` y su referencia de voz hablada. Con otra persona, pide o busca un par de transcripciones suyas: un guion que no suena a quien lo dice se nota en la primera frase.

Español de España. Suposiciones como `[suposición]`; hechos que faltan, `[DATO: …, pendiente]`; vivencias que solo la persona puede contar, `[ANÉCDOTA REAL: …]`.

## Modo 1 · Tanda

### Paso 1. Reparto
Lee `references/seleccion.md`. Fija cuántos reels por función según el momento y reparte pilares y avatares. Si no dicen cantidad, propón según la frecuencia de la cuenta; sin ese dato, 8.

### Paso 2. Tabla, y parada
Lee `references/estructuras.md` y `references/formatos.md`. Entrega la tabla y espera el visto bueno antes de escribir:

| # | Función | Pilar · avatar | Ángulo | Estructura | Idea en una frase | Formato · persona | CTA |
| --- | --- | --- | --- | --- | --- | --- | --- |

- Ningún ángulo repetido, ni dos reels seguidos con el mismo formato.
- Alterna estructuras: nunca dos seguidas iguales y, desde seis reels, ninguna por encima de un tercio.
- Indica cuáles llevan el esqueleto de retención (los de 45-90 segundos).
- La idea en una frase se entiende sin conocer el proyecto. Si no, está verde.

Con «hazlo entero» o «sin parar», sigue sin esperar.

### Paso 3. Guiones
Lee `references/guion.md` y `references/ganchos.md`, y abre solo los archivos de ángulos que toquen (`angulos-problema`, `-solucion`, `-confianza`, `-transversales`).

Escribe primero el **cierre** (la idea final), luego el gancho y al final el resto: si no sabes en qué frase acaba, el reel divaga. Léelo en voz alta. Las frases escritas para leer (subordinadas, incisos, tres adjetivos) se parten.

### Paso 4. Comprobar
Guarda la tanda con el mismo esquema que `assets/tanda-ejemplo.json` (cada reel lleva su clave de `estructura` y los bloques de esa estructura) y ejecuta:

```bash
python3 scripts/comprobar_tanda.py tanda.json --usadas "CALMA,MITO"
```

En `--usadas`, las palabras de «comenta X» que ya están activas. Corrige los errores; los avisos se valoran. Si no puedes ejecutar código, repasa los mismos puntos a mano.

**Códigos:** los del proyecto si existen. Si no, `reel-NN-palabra`, continuando la numeración.

### Paso 5. Entrega
En el chat, salvo que pidan documento. Tabla de la tanda y, por cada reel:

```
### reel-03-senales · Registro · 13 Diagnóstico · Señales
Avatar · pilar · formato · persona · duración
**En pantalla y portada:** …
**Se ve:** …

**[GANCHO]** …
**[GANCHO 2]** …
**[…]** los bloques de su estructura, con su nombre y en su orden
**[CIERRE]** …
**[CTA]** …
**[CTA TIKTOK]** … (solo si cambia)

**Texto de la publicación:** …
**Pendiente:** … (si hay)
```

Con más de cinco reels, entrega por bloques e indica cuántos van. Al final, **plan de grabación**: reels agrupados por persona, lugar y ropa, con los segundos ganchos y los CTA de TikTok en la misma toma. Y las palabras que hay que dar de alta en la automatización.

## Modo 2 · Reel suelto

Si solo hay un tema, propón tres enfoques con estructuras distintas (gancho y cierre de cada uno), recomienda uno y escribe el elegido. Si la idea ya está clara, escríbelo directamente con dos ganchos.

## Modo 3 · Revisar

1. En dos líneas: qué función y qué estructura tiene (o cuál le iría mejor) y cuál es su mayor fallo.
2. Tabla con solo las frases que cambian: dice · propongo · por qué.
3. Dos ganchos alternativos si el suyo no para.

Respeta lo que funciona y su forma de hablar. Ofrece la versión completa al final.

## Modo 4 · Reciclar

Sigue `references/reciclar.md`.

## Modo 5 · Aprender

Sigue `references/lectura-datos.md`.

## Líneas que no se cruzan

- **Nada inventado:** anécdotas, cifras, estudios, testimonios o comentarios. «Hay estudios que…» exige el estudio.
- **La persona solo dice lo que es verdad para ella** y lo que sostendría en un directo.
- **Temas delicados** (separación, salud, dinero, duelo): se acompaña, no se empuja a decidir ni se diagnostica. Sin promesas de curación ni de ganancias, y se distingue la información general del consejo individual.
- **Lo que se cierra con «te envío» existe** y la automatización funciona.
- **No se publica nada:** se entregan guiones. Programar o publicar lo decide la persona.

## Antes de entregar

1. Sin el CTA, ¿sigue mereciendo la pena?
2. ¿El gancho se entiende sin saber quién habla?
3. ¿Se cierra dentro del vídeo todo lo que se abre (pendiente, bucles)?
4. ¿Podría decirlo cualquier otra cuenta del sector? Falta un ejemplo propio.
5. ¿Hay una sola idea?
