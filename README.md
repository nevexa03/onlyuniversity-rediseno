# Only University · rediseño

Propuesta de nuevo diseño para onlyuniversity.es: festivo y con energía, con los colores de la marca
(azul `#2AB8EA`, naranja `#F99914`, blanco) y toda la información de la web actual, reordenada y pulida.

- Vista previa: https://nevexa03.github.io/onlyuniversity-rediseno/ (fuera de Google: `noindex` y `robots.txt` cerrado)
- La réplica exacta de la web actual está en otro repositorio: `nevexa03/onlyuniversity-maqueta`.

## Qué hay

| Ruta | Qué es |
|---|---|
| `DESIGN.md` | Sistema de diseño: colores con su uso, tipografías, espacios, componentes |
| `build.py` | Genera todas las páginas (mismas URLs que la web actual) |
| `src/data.py` | Textos: destinos, precios, qué incluye, excursiones, preguntas, historia |
| `src/content/` | Entradas del blog y textos legales |
| `src/reviews.json` | Reseñas de Google que muestra la web actual |
| `assets/css/site.css`, `assets/js/site.js` | Estilos y comportamiento (sin librerías) |
| `assets/img`, `assets/video` | Fotos WebP (600/1000/1400/1920 px) y vídeo de portada |

## Generar

```bash
python3 -I build.py
```

`python3 -I build.py --limpiar` además borra las fotos que ninguna página usa. Si una página nueva necesita
una foto borrada, cópiala desde `assets/img` del repositorio `onlyuniversity-maqueta`.

## Formulario de presupuesto

Está preparado para un servicio de correo (Formspree, Netlify Forms o un servidor propio). Para activarlo,
pon la URL del servicio en `FORM_ENDPOINT` dentro de `build.py` y vuelve a generar. Mientras esté vacío,
el formulario valida los campos y muestra un aviso de maqueta en lugar de enviar.

## Antes de publicar en onlyuniversity.es

1. `NOINDEX = False` en `build.py` (abre `robots.txt` y quita `noindex`).
2. Conectar el formulario (`FORM_ENDPOINT`).
3. Volver a generar y subir.
