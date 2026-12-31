# Videos con Blender

Una skill para que tu agente de IA (Claude Code o Codex) haga videos animados de alta calidad para tu negocio. Es la versión para compartir de la que usé para hacer "Ya, basta.", el video de [Fludd](https://fludd.cl).

## Qué necesitas

- Claude Code (yo uso Opus 5.6) o Codex (GPT-6.3 Astra). Los dos son pagados.
- [Blender](https://www.blender.org/download/), [FFmpeg](https://ffmpeg.org/download.html) y Python 3.10 o más nuevo. Gratis.
- Una tarjeta gráfica decente para el render final. Con una RTX 3060 Ti, 45 segundos de video tomaron cerca de 1 hora 40.
- Codex, si quieres que Astra componga la música. Es el que puede escuchar.

## Cómo se instala

Pega esto en tu agente:

> Instala esta skill para que quede disponible en todos mis proyectos: https://github.com/aqf1244-spec/videos-con-blender
> Lee el código antes de instalarlo y revisa si me falta Blender o FFmpeg.

A mano, para Claude Code:

```bash
git clone https://github.com/aqf1244-spec/videos-con-blender ~/.claude/skills/videos-con-blender
```

Para Codex, cambia la carpeta por `~/.agents/skills/videos-con-blender`.

## Cómo se usa

> Hazme un video de lanzamiento de [producto]. Quiero que se sienta como una producción de 50.000 dólares, con mucha atención al detalle. Y que sea chistoso.

Después corrige como lo harías con una persona: "la música no me gusta", "este texto no se alcanza a leer". Yo necesité varias vueltas.

## Qué trae

| Archivo | Para qué sirve |
|---|---|
| `SKILL.md` | La forma de trabajo: idea, escenas, borrador, render, música y correcciones |
| `motor/render.py` | Renderiza en Blender y permite rehacer solo los cuadros malos |
| `motor/revisar.py` | Busca parpadeos y errores, y arma hojas de cuadros para mirar el video |
| `motor/oidos.py` y `motor/componer.py` | Le dan oídos a Astra para que componga la música escuchándola |
| `motor/mezclar.py` | Une imagen y música con el volumen que usan las redes |
| `ejemplo/scene.py` | Una escena de cinco segundos para probar que todo funciona |

## Límites

Se probó en Linux con Blender 5.3 y una tarjeta NVIDIA. En Mac y Windows debería funcionar, pero no está probado. No sale perfecto a la primera.

## Autoría

Hecha por Alonso, de Fludd, con sus agentes. El texto y el código son propios. Para aprender antes de armarla estudié, entre otros, las guías de motion de [@0xMovez](https://x.com/0xMovez) y la selección de repos de [@0xclayo](https://x.com/0xclayo). Nada de eso viene incluido.

Licencia MIT: úsala, cámbiala y compártela.
