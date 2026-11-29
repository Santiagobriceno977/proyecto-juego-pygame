# Animaciones provisionales

Las hojas originales se conservan sin recortar ni reescalar: 384 × 64 px,
seis celdas de 64 × 64 con transparencia. Se dibujan alineadas por los pies.

- `jugador_idle.png`: reposo de pie, en el suelo, sin movimiento horizontal.
  Diez actualizaciones por fotograma (6 fotogramas por segundo a 60 FPS).
  La hoja original mira a la derecha y se refleja al mirar a la izquierda.
- `enemigo1.png`: caminata durante la patrulla. Ocho actualizaciones por
  fotograma (7,5 fotogramas por segundo). La hoja original mira a la izquierda.
  Si se detiene durante la patrulla, muestra el primer fotograma.

La pausa congela ambos ciclos. Al salir del estado correspondiente se reinicia
el ciclo. Las colisiones permanecen separadas del dibujo: 32 × 48 para los
cuerpos actuales y 32 × 24 para el jugador agachado. Por eso las partes del
dibujo que sobresalen no amplían el área que recibe daño.

Mientras faltan las otras hojas, el jugador conserva los rectángulos verdes
al moverse, saltar o agacharse; el enemigo conserva las poses con pygame.draw
al perseguir, atacar, saltar o recibir daño. No se utiliza la caminata como carrera.
Si falta una hoja o no tiene las dimensiones esperadas, se usa la representación
provisional. Las imágenes se cargan al crear el personaje, no en cada fotograma.
