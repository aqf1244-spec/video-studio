# Video Studio

Pídele un video a tu agente y lo hace completo en Blender: la idea, las escenas, la animación, la música y el render. Funciona con Claude Code y Codex.

<img src="ejemplo/tostadito.gif" width="400" alt="Anuncio animado de una tostadora roja que manda un mensaje cuando el pan está listo">

> Hazme un video de lanzamiento de Tostadito, una tostadora que avisa por WhatsApp cuando el pan está listo. Quiero que se sienta como una producción de 50.000 dólares, con mucha atención al detalle. Y que sea chistoso.

Salió con ese pedido, un límite de 6 segundos y sin música. Nadie lo corrigió. Tostadito no existe: el agente inventó el diseño, el chiste y las escenas.

## Instalación

Pégale esto a tu agente:

```text
Instala esta skill para todos mis proyectos: https://github.com/aqf1244-spec/video-studio
Revisa el código antes y dime si me falta algo para usarla.
```

O hazlo a mano:

```bash
# Claude Code
git clone https://github.com/aqf1244-spec/video-studio ~/.claude/skills/video-studio

# Codex
git clone https://github.com/aqf1244-spec/video-studio ~/.agents/skills/video-studio
```

## Qué necesitas

- [Blender](https://www.blender.org/download/), [FFmpeg](https://ffmpeg.org/download.html) y Python 3.10 o superior.
- Una tarjeta gráfica decente. Con una RTX 3060 Ti, 45 segundos en alta calidad se demoran cerca de 1 hora 40.
- Codex con GPT-6.3 Astra, solo si quieres música original. Es el modelo que puede escuchar lo que compone.

## Cómo trabaja

1. Busca una idea que sostenga todo el video y escribe el guion.
2. Arma las escenas en Blender con Python. Todo queda editable.
3. Renderiza un borrador rápido, lo mira cuadro por cuadro y corrige.
4. Hace el render final. Si falla un tramo, repite solo esos cuadros.
5. Compone la música, la escucha y la mezcla con el volumen que usan las redes.

Después corrige tú, como lo harías con una persona: "la música no me gusta", "este texto no se alcanza a leer". Cuenta con varias vueltas.

## Estado

Probado en Linux con Blender 5.3 y una tarjeta NVIDIA. Falta probarlo en Mac y Windows: si lo usas ahí, abre un issue y cuéntame cómo te fue.

## Créditos y licencia

Hecho por Alonso, fundador de [Fludd](https://fludd.cl). Aprendí mucho de las guías de motion de [@0xMovez](https://x.com/0xMovez) y de los repos que recopiló [@0xclayo](https://x.com/0xclayo).

[MIT](LICENSE): úsalo, cámbialo y compártelo.
