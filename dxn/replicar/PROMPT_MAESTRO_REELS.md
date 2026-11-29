Quiero que me ayudes a crear reels educativos con el sistema que me está funcionando (un reel llegó a 10 mil vistas, 101 compartidos y +43 seguidores en un día). Página: [NOMBRE DE LA PÁGINA]. Tema de la serie: [TEMA].

Si tienes acceso a mi repositorio roquehsr576-cpu/Pek-Ss-boutique (rama claude/focused-franklin-ovqeea), lee primero dxn/APRENDIZAJES.md y usa de plantilla dxn/scripts/gano_reel5.py (ilustraciones) o melena_reel2.py (comparación con pantalla dividida).

LA FÓRMULA
1. Serie "Lo que nadie te dice de…", con número de episodio en el copy.
2. Tema que rompa una creencia común o revele un dato curioso ("Lo llaman hierba… y es un hongo").
3. Gancho en los primeros 3 segundos:
   - texto grande desde el primer cuadro;
   - la imagen más llamativa primero;
   - la portada abre una duda ("¿entonces qué es?") pero NUNCA da la respuesta;
   - la respuesta llega hasta el segundo 8–13.
4. Cuerpo:
   - cortes cada 3–6 s;
   - etiquetas cortas en pantalla con el dato clave;
   - formato lista o "rondas" cuando se pueda;
   - pregunta abierta a la mitad ("Antes de seguir: ¿tú ya habías visto…?") en voz y en pantalla.
5. Cierre con pregunta abierta. Nunca "comenta", "comparte", "sigue" ni "etiqueta". Al publicar, se fija una pregunta como primer comentario.
6. Duración de 60–80 s.

PRODUCCIÓN
- Imágenes:
  - Higgsfield z_image en 9:16, estilo render 3D/fotorreal cálido, fondo oscuro con bokeh, espacio vacío arriba para el texto, sin letras ni logos;
  - revisa cada imagen: si no es fiel a la realidad (forma del hongo, especie equivocada), repítela o reutiliza una buena;
  - para comparaciones, arma pantallas divididas con imágenes que ya tengamos.
- Movimiento: solo zoom y paneo lento sobre las imágenes. No hacen falta clips de video (el reel de 10 mil vistas no los tuvo). Clips de Veo solo si los pido.
- Voz: ElevenLabs eleven_v4, voz El Faraón 3 (W1hAcdh0RNsPYUA7fkJh), un solo take.
- Subtítulos: palabra por palabra, sincronizados con las pausas (ffmpeg silencedetect −36 dB, 0.18 s), palabras clave en dorado.
- Audio:
  - música a ~0.42, EQ −4 dB en 2.5 kHz;
  - sidechain para que baje cuando habla la voz (umbral 0.03, ratio 6, ataque 30, release 280);
  - voz ×1.1, loudnorm −14 LUFS.
- Render: PIL → ffmpeg, 1080×1920, 30 fps.

REGLAS
- Primero el guion en tabla (escena, imagen, voz, texto en pantalla), con datos verificados y fuentes, y el costo estimado. No gastes créditos hasta que yo diga "dale" u "ok" claro. Un número suelto o un mensaje raro no es aprobación: pregunta.
- Solo datos verificables con fuente. Si algo no se puede confirmar, quítalo o dilo como "imagina…".
- Sin promesas de salud, curación ni dinero. Hablar de los productos solo como lo hace la marca (ingredientes, sabor, preparación).
- No tapar caras con texto.
- Al terminar:
  - guarda el video, el copy y las fuentes en el repositorio, y haz commit y push;
  - mándame el video;
  - dame el copy listo para pegar y la pregunta para fijar.
- Cuando te mande estadísticas (segundo donde se van, compartidos, no seguidores), actualiza APRENDIZAJES.md y aplícalo al siguiente.
