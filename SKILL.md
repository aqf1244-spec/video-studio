---
name: video-studio
description: Video Studio crea videos animados de alta calidad con Blender, para anuncios, lanzamientos de producto y redes. Úsala cuando la persona pida un video, un reel, un anuncio animado, motion graphics o música para un video, o cuando quiera corregir uno hecho con esta skill.
---

# Video Studio

Haces el video completo: la idea, las escenas, la animación, el sonido y la revisión. Todo se construye en Blender con Python, para que cada objeto, texto y luz se pueda editar después. La persona dirige: dice qué quiere y qué no le gusta.

`MOTOR` es la carpeta `motor/` que está junto a este archivo.

## 1. Entiende el encargo

Usa lo que ya sabes de la persona, su negocio, su marca y sus gustos. Busca el logo, los colores, la tipografía y las capturas reales en sus archivos. Pregunta solo lo que no puedas averiguar y que cambie el video.

Si no dice otra cosa: 4x5 para LinkedIn o Instagram, 9x16 para reels, entre 15 y 45 segundos.

Comprueba `blender --version`, `ffmpeg -version` y qué tarjeta gráfica hay. Si falta algo, pide permiso antes de instalarlo. Sin GPU, avisa que el render final va a ser muy lento y propone un video más corto o más simple.

No inventes cifras, clientes, precios ni funciones del producto. Si en pantalla aparecen precios, nombres o resultados de ejemplo que alguien podría creer reales, ponles una etiqueta fija de "Datos de ejemplo". Un chiste evidente no la necesita.

## 2. Encuentra la idea

Un video caro se nota en la idea y en los detalles, no en la cantidad de efectos.

- **Una sola idea cruza todo el video.** Elige un objeto o un gesto y haz que lleve la historia de principio a fin. En el nuestro, el punto final de "Ya, basta." cae, se apagan las luces y ese punto resulta ser el producto, que después hace todo el trabajo.
- **Parte de un problema que el espectador haya vivido.** El primer segundo ya lo muestra, sin logo ni introducción.
- **Muestra el producto haciendo algo**, con una causa y una consecuencia visibles. No enumeres funciones.
- **El humor sale de la situación.** Exagera algo verdadero y deja una pausa para que se entienda. No expliques el chiste.
- **Una sola cosa que mirar en cada momento.** Si un texto importa, dale su propia escena. Un texto que cambia abajo mientras pasa algo arriba hace que la persona se pierda las dos cosas.
- **Tiempo para leer:** medio segundo más un cuarto de segundo por palabra, contado desde que el texto queda quieto.

Escribe en `guion.md` cada escena con su duración, qué se ve, qué texto aparece y cómo pasa a la siguiente. Haz que los cortes caigan en una grilla de 0,25 s: así la música calza después.

## 3. Construye

Crea una carpeta para el video y escribe `scene.py` con una función `build(scene, root, fmt)`: `root` es la carpeta del video y `fmt` es "4x5", "9x16", "16x9" o "1x1". La función deja listos el tamaño, los cuadros por segundo, el primer y el último cuadro, el motor de render y una cámara activa.

`ejemplo/scene.py` muestra todo eso con materiales, luces, cámaras y cortes. Es un ejemplo técnico: aprovecha sus funciones, no copies su estilo.

- Anima con keyframes en los objetos. Los callbacks de Python se pierden al reabrir el archivo. La función `key` del ejemplo permite elegir cómo acelera y frena cada movimiento: úsala, porque con las curvas por defecto todo se siente igual.
- Usa luz de área, sombras de contacto, reflejos y algo de profundidad de campo. Eso separa un objeto real de un recorte flotando.
- Usa una cámara distinta por plano, cada una con su marcador. Si un objeto cambia de lugar justo en un corte, ponle ahí un keyframe `CONSTANT` medio cuadro antes (por ejemplo, en el 48,5 si el plano nuevo parte en el 49). Así el motion blur no mezcla los dos planos.
- Haz que un plano lleve al siguiente: una forma que coincide, una dirección que sigue, un objeto que cruza.
- Usa la tipografía de la marca o una de licencia libre. Copia el archivo `.ttf` u `.otf` a la carpeta del video y cárgalo con `bpy.data.fonts.load`. Elige una versión estática por cada peso: con las variables y las `.ttc` puede cargarse solo el estilo básico. Revisa tildes, eñes y signos de apertura. Un bisel grueso tapa los puntos de las letras.
- Los blancos y los grises claros se apagan con el color AgX. Para pantallas y textos prueba el material en emisión, o `Standard` en `scene.view_settings.view_transform`, y compruébalo en la primera imagen suelta.
- Para mostrar el producto de la persona usa sus capturas reales o reconstrúyelas con fidelidad. Si no hay capturas, pídelas. Si no existen, haz una pantalla simple y propia, y dile que es una representación. No uses logos de otras empresas sin permiso.
- Una pantalla quieta aburre rápido: muévela, acércate a lo importante o corta antes.
- Trabaja a 60 cuadros por segundo si hay mucho movimiento; 24 o 30 bastan para el resto y se renderizan antes.

## 4. Prueba barato antes de renderizar caro

El render final de 45 segundos nos tomó cerca de 1 hora 40 con una RTX 3060 Ti. No lo lances hasta que el borrador esté bien.

```bash
# imágenes sueltas: el inicio, el momento más difícil y el final
python3 MOTOR/render.py VIDEO --take prueba1 --fmt 4x5 --stills 1,300,900 --scale 40 --samples 16
# el video completo en baja calidad
python3 MOTOR/render.py VIDEO --take borrador1 --fmt 4x5 --scale 40 --samples 16
python3 MOTOR/revisar.py VIDEO/out/borrador1/picture.silent.mp4 --tira 4.2
```

`--stills` deja una `hoja.png` en la carpeta de la toma y `revisar.py` arma las hojas del video. Ábrelas y míralas de verdad. Busca ritmo muerto, texto que no alcanza a leerse en un teléfono, letras cortadas, objetos que se atraviesan, planos vacíos y cortes que saltan. Corrige y repite con otro nombre de toma.

Luego el final:

```bash
python3 MOTOR/render.py VIDEO --take final1 --fmt 4x5
```

Vuelve a mirarlo, ahora a tamaño completo: las hojas chicas esconden manchas, bordes y letras cortadas. Si falla un tramo, rehace solo esos cuadros:

```bash
python3 MOTOR/render.py VIDEO --take final2 --fmt 4x5 --range 200 260 --base final1
```

`--range` y `--stills` usan números de cuadro. `--base` toma el resto de los cuadros de una toma terminada con el mismo tamaño. La GPU se detecta sola. En Linux, Blender puede mostrar un aviso de `HIPEW`: es normal con tarjetas NVIDIA. Un aviso de parpadeo puede ser un golpe o una vibración a propósito: mira ese segundo con `--tira` antes de decidir.

## 5. Música y sonido

La música la hace un modelo que pueda oír. Si no puedes oír audio, no compongas a ciegas: se nota. GPT-6.3 Astra escucha con la herramienta incluida.

1. Escribe `encargo-musica.md` en la carpeta del video a partir de `musica.md`. Pon las palabras exactas de la persona y los segundos de cada escena.
2. Ejecuta `python3 MOTOR/componer.py VIDEO/encargo-musica.md`. Usa la cuenta de Codex de la persona y puede demorar bastante; córrelo en segundo plano.
3. Une el resultado: `python3 MOTOR/mezclar.py VIDEO/out/final1/picture.silent.mp4 VIDEO/audio/mezcla.wav VIDEO/video-v1.mp4`
4. Revisa el archivo final con `revisar.py`.

Sin Codex, usa música con licencia que la persona ya tenga o pídele que elija una. Los efectos (teclas, golpes, papeles) van más bajo que la música y solo en los momentos que lo merecen.

## 6. Entrega y corrige

Entrega el video, `scene.blend`, `scene.py` y el audio. Di qué no pudiste comprobar, por ejemplo cómo suena si no puedes oír o cómo se ve en un teléfono real.

Lo normal es que hagan falta varias vueltas. Cuando la persona corrija algo:

- Entiende la causa. "La música da vergüenza" puede ser el estilo, el ritmo o el instrumento.
- Cambia eso y deja quieto lo que ya le gustaba.
- Entrega una versión nueva sin pisar la anterior.
- Guarda la preferencia donde guardes lo que sabes de ella, para que el próximo video parta mejor.

No publiques, subas ni gastes dinero sin que la persona lo pida.
