# DESIGN.md · Only University (rediseño)

Dirección: **festiva y con energía**. Es la web de "el mejor viaje de tu vida" para universitarios de 21–24 años:
fotos grandes de grupo, titulares a rotulador, pegatinas de precio, cinta de destinos en movimiento.
Siempre con los colores de marca (azul, naranja, blanco) y sin perder claridad: precio, qué incluye y cómo reservar
tienen que entenderse en segundos.

> La dirección no se ha comparado con webs reales (UXKIN no estaba conectado). Se basa en la marca actual
> (colores, tipografías y dibujos de onlyuniversity.es) y en las reglas de abajo.

## Color

| Token | Valor | Uso |
|---|---|---|
| `--azul` | `#2AB8EA` | Azul de marca (el del logo). Fondos de sección: cifras, historia, Open Groups, pie. También pegatinas e iconos. **Nunca texto pequeño sobre blanco** (2,3:1). |
| `--azul-t` | `#0A6A91` | Azul para texto y enlaces sobre blanco o crema (5,7:1). |
| `--azul-claro` | `#E6F6FD` | Fondo suave de secciones alternas y chips. |
| `--naranja` | `#F99914` | Naranja de marca: **acción principal** (botones), precios en pegatina, cinta de destinos. Siempre con texto `--tinta` encima (7,7:1). |
| `--naranja-t` | `#A85300` | Naranja para texto sobre blanco o crema (5,1:1), solo acentos cortos. |
| `--naranja-g` | `#D57200` | Naranja para **titulares grandes** sobre blanco o crema (3,4:1 y 3,2:1): palabras destacadas de los títulos, títulos de excursiones y Open Groups, subtítulos del blog. Nunca en texto pequeño. |
| `--tinta` | `#0B1E33` | Texto principal y botones oscuros. No se usa como fondo de sección (las secciones de color van en azul de marca). Sobre azul 7,3:1, sobre naranja 7,7:1. |
| `--gris` | `#4A5A6C` | Texto secundario (7:1). |
| `--crema` | `#FFF8EC` | Fondo cálido alterno ("arena"). |
| `--blanco` | `#FFFFFF` | Fondo base. |
| `--wa` | `#25D366` | Solo WhatsApp, con texto `--tinta`. |
| `--ok` / `--error` | `#1F7A4D` / `#C0392B` | Validación del formulario. |

Reglas (decisión de la marca): **sobre el azul de marca todo el texto va en blanco** (cabecera, cabeceras de página, cifras, Open Groups, historia, pie, cajas azules), con una sombra suave en los titulares. Sobre naranja el texto es `--tinta`. Texto blanco también sobre `--tinta` y fotos oscurecidas. Nota: blanco sobre `--azul` da 2,3:1, por debajo del mínimo AA; la marca lo prefiere así.

Naranja en textos: las palabras destacadas de cada título van en `--naranja-g` sobre fondo claro y en etiqueta naranja (fondo `--naranja`, texto `--tinta`) sobre azul. Las etiquetas pequeñas sobre los títulos (kicker) son una pegatina naranja con texto `--tinta`. Sobre fotos oscurecidas se usa `--naranja` tal cual.
Sin degradados morados ni efectos cristal. Sin modo oscuro (la marca es luminosa).

## Tipografía

- **Display:** Permanent Marker (la "letra Only University" de la web actual). Titulares H1–H2, precios, cifras, pegatinas. Nunca en párrafos.
- **Texto:** Poppins 400 / 600 / 700.

| Paso | Tamaño | Interlineado | Uso |
|---|---|---|---|
| `--t-hero` | clamp(2.8rem, 1.6rem + 6vw, 6.2rem) | 0.95 | H1 de portada y destinos |
| `--t-1` | clamp(2.2rem, 1.4rem + 3.6vw, 4rem) | 1.02 | H1 de páginas interiores |
| `--t-2` | clamp(1.9rem, 1.3rem + 2.4vw, 3.1rem) | 1.08 | H2 de sección |
| `--t-3` | 1.3rem | 1.3 | H3 (Poppins 700) |
| `--t-lead` | 1.15rem | 1.6 | Entradillas |
| `--t-base` | 1rem (16px) | 1.65 | Párrafos (máx. 68 caracteres) |
| `--t-small` | .875rem | 1.5 | Etiquetas, notas |

## Espacio y medidas

Escala de 8: 4 · 8 · 12 · 16 · 24 · 32 · 48 · 64 · 96 · 128 px (`--s-1` … `--s-10`).
Secciones: `clamp(64px, 9vw, 128px)` arriba y abajo. Ancho de contenido 1240 px; texto largo 720 px.

## Forma y profundidad

- Radios: `--r-s` 10px (inputs, chips), `--r-m` 18px (tarjetas), `--r-l` 28px (fotos grandes), `999px` botones y pegatinas.
- Una sombra: `--sombra` = 0 14px 34px -14px rgba(11,30,51,.35). Las tarjetas de destino suben 6px al pasar el ratón.
- Inclinaciones de "pegatina": −3°, 2°, −6° (precios, polaroids, sello). Con `prefers-reduced-motion` se mantienen pero no se animan.

## Componentes

- **Botones:** primario (naranja + tinta), secundario (contorno tinta, o blanco sobre fotos), WhatsApp (verde + tinta). Altura mínima 48px, texto Poppins 700. Hover: sube 2px y sombra; foco: anillo de 3px `--azul-t` con 3px de separación; deshabilitado: 45 % opacidad.
- **Enlaces:** `--azul-t` subrayado al pasar el ratón; en texto largo, siempre subrayados.
- **Inputs:** borde 2px `#C9D3DD`, radio `--r-s`, foco `--azul-t`, error `--error` con mensaje debajo.
- **Tarjeta de destino:** foto vertical a sangre, nombre a rotulador, pegatina naranja "desde X €" inclinada, chips de etiqueta.
- **Pegatina / sello:** círculo o píldora inclinada; el sello "el mejor viaje de tu vida" gira lento en la portada.
- **Cinta de destinos:** banda naranja inclinada −2° con los destinos desplazándose (se para con movimiento reducido).
- **FAQ:** `<details>` con "+" que gira; respuestas cortas.
- **Navegación:** barra blanca fija que se compacta al hacer scroll; menú de destinos con precio; en móvil, panel a pantalla completa.
- **WhatsApp fijo:** botón verde abajo a la derecha con mensaje preparado según la página (destino, blog, general).
- **Barra de reserva móvil:** en fichas de destino, barra inferior con "desde X €" + "Pedir presupuesto".
- **Logo:** rótulo vectorial `assets/img/logo-only-university-rotulo.svg` (sin círculo, con su contorno blanco). En la cabecera va sobre un círculo azul cortado por la esquina superior izquierda, con borde blanco, como en los carteles de la marca; se reduce al bajar y en móvil.
- **Llamada final («¿Hablamos de vuestro viaje?»):** fondo `--crema`, título tinta con etiqueta naranja, avión azul, botón «Pedir presupuesto» naranja y WhatsApp verde. Si la sección anterior también es crema, las separa una línea discontinua naranja.
- **Pie:** fondo `--azul` con texto blanco; contacto, destinos y legales. Cierra con el logo original enderezado (`logo-only-university-recto.webp`, la ilustración real con su degradado gris y huecos transparentes), centrado a un máximo de 700 px y sombra suave.
- **Cabecera:** transparente sobre el vídeo o la foto de portada; en cuanto es sólida (al bajar o en páginas sin foto) es `--azul` con texto blanco.

## Imágenes e iconos

- Fotos reales de los viajes (WebP optimizado, 600/1000/1400/1920 px). Fotos grandes a sangre, collages tipo polaroid con marco blanco e inclinación.
- Dibujos de la marca (mundo, avión, flecha, pinceles, sello) como acentos, nunca como relleno.
- Iconos: SVG de trazo 2px, redondeados, en línea (sin emoji).
- Vídeo de portada con póster; versión vertical en móvil.

## Vuelo de ventajas (home)
- La sección «Por qué viajar con Only University» es una ruta de vuelo: un avión naranja baja con el scroll por una línea punteada azul que se va pintando de naranja.
- Cada ventaja empieza bloqueada (candado, tarjeta en gris y desenfocada) y se desbloquea al paso del avión (check naranja, borde naranja, pequeño rebote). Contador «x/6 ventajas desbloqueadas».
- Sin JavaScript o con «reducir movimiento» todas las ventajas se ven desbloqueadas y sin avión.

## Pasos de reserva (home, Cómo reservar, Toda la info)
- Una maleta naranja rueda por una pista punteada que une los números de los 4 pasos (horizontal en ordenador, vertical a la izquierda en tablet y móvil) y la va pintando de naranja con el scroll.
- Cada paso empieza pendiente (borde discontinuo, número en blanco) y se completa al llegar la maleta: número en color con rebote y ✓ naranja. Al final aparece el sello «¡Maleta lista!».
- El texto de los pasos pendientes mantiene el contraste completo. Sin JavaScript o con «reducir movimiento» se ven todos completos.

## Así se vive un viaje Only (home)
- Mesa de polaroids: al llegar, las 8 fotos caen una a una sobre la mesa, esparcidas y giradas.
- Ordenador: se arrastran con el ratón y un clic abre la foto en grande (visor común con flechas, Esc y deslizar). Sin botón de barajar.
- Móvil (≤700 px): mazo de fotos; deslizar la de arriba a un lado la manda al fondo, «Siguiente foto» hace lo mismo y tocarla la abre en grande. El scroll vertical de la página no se bloquea.
- Sin JavaScript: tira horizontal de polaroids con scroll.

## Opiniones como historias (home, destinos, Cómo reservar, Conócenos)
- Las reseñas de Google se ven como «historias»: caras con aro degradado naranja-azul (gris cuando ya se ha visto, más grande la actual) y una tarjeta grande con barras de progreso arriba.
- Avanzan solas (más tiempo cuanto más larga es la reseña) y se paran al pasar el ratón por encima, al tener el foco dentro, con el botón de pausa o si la sección no está en pantalla. Flechas, toque en una cara o deslizar en móvil.
- Ordenador: dos columnas (título y caras a la izquierda, tarjeta a la derecha). Hasta 900 px: una columna con las caras en fila deslizable.
- Con «reducir movimiento» empiezan en pausa. Sin JavaScript: carril de tarjetas con flechas.
