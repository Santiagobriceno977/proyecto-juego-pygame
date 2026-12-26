# Lore y Documento de Diseño (GDD)

> Este documento distingue explícitamente entre lo **confirmado**, lo que está **en revisión**, lo que es **spoiler/no debe revelarse al principio**, y lo que ya está **implementado** vs. **planeado**.

## 1. Premisa y ambientación

- **Género y tono:** Shooter-plataformas 2D de ciencia ficción y horror corporal (biopunk).
- **Detonante:** Una señal captada por telescopios de la NASA advierte de una amenaza.
- **Escenarios:**
  - Estación principal en la Tierra, junto a una zona de hangares y lanzamientos.
  - Bases subterráneas existentes.
  - Posibles secuencias/zonas fuera de la Tierra en el futuro.

## 2. Origen de las criaturas y el meteorito

- **Dirección actual (en reconsideración):** Las criaturas serían mutaciones de humanos que viajaron al espacio y regresaron miles de años después. Esto permite que Jhan pueda encontrarlas también fuera de la Tierra.
- **Idea antigua (no totalmente descartada):** Origen demoníaco. Tratarla como hipótesis secundaria o descartable, no como canon fijo.
- **El meteorito (SPOILER — no revelar demasiado pronto):**
  - Al principio, los investigadores creen que conduce a *otra dimensión*.
  - La posible explicación real es que funciona como un portal a *otra parte del mismo universo*.
  - Los textos, diálogos y pistas iniciales no deben adelantar la explicación real.

## 3. Personajes

### Jhan (jugador)
- Trabajador/superviviente antes de la masacre.
- **Diseño visual (pixel art):** Ropa de trabajo, piel clara, cabello negro lacio y gafas.

### Hope (asistente)
- Comenzó como **asistente virtual**, no como robot.
- **Posible forma física:** Pantalla agrietada que proyecta un ojo incompleto y más pequeño; esa asimetría a Jhan le parece adorable.
- **Vehículos (planeado):** Jhan la incorporó a pequeñas aeronaves para escapar. La idea es que pueda conectarse a distintos transportes, aunque algunos vehículos complejos requieran intervención humana y otros puedan depender de la IA.

## 4. Dirección artística (pixel art)

- **Jugador:** Pixel art con ropa de trabajo, piel clara, cabello negro lacio y gafas.
- **Enemigos biopunk:** Piel gris con tonos rojos, cabeza humana y dentadura grande; poses de desplazamiento apoyadas en dos brazos.
- **UI / HUD:** Estética retro-sci-fi ámbar (`VT323` para estilo retro, `Rajdhani` para lectura general) sobre fondo de hangar.

## 5. Flujo de menús y pantallas

- **Menú principal:** `Iniciar Partida`, `Controles`, `Salir`.
- **Selección de niveles:** `Nivel de prueba`, `Nivel 01 · Tierra`, `Volver`.
- **Pausa:** `Reanudar`, `Salir al selector`.
- **Game Over:** `Reiniciar`, `Exit` (regresa a la selección de niveles).

## 6. Estado actual: implementado vs. planeado

### Implementado en código
- Máquina de estados de menús, controles, selector de niveles, pausa (congela tiempos de daño/recarga y audio) y Game Over (`main.py`, `menu.py`, `partida.py`).
- Música de fondo continua en `MENU`, `NIVELES` y `CONTROLES` (`assets/sounds/background_music.ogg`).
- Tres armas con stats centralizados en `config.py`: `Pistola`, `Escopeta` y `Metralleta`, con recarga, sonido e iconos.
- HUD ámbar superior de Hope con `HP %`, `AP %`, nombre/icono de arma, munición e indicador `RECARGANDO` (`hud.py`).
- Aparición de enemigos ligada al avance horizontal del jugador mediante `SpawnManager` (`entities/enemies/spawn_manager.py`).
- Enemigos con patrulla, persecución (por visión o por recibir un disparo), zarpazo anunciado (preparación/golpe/recuperación), tambaleo y salto corto (`entities/enemies/enemy.py`).
- Nivel 01 en Tiled (`assets/maps/nivel_01.tmx`) con suelo de **96 px** (tiles de 32×32 px).
- Sprites provisionales solo para reposo del jugador (`jugador_idle.png`) y patrulla del enemigo (`enemigo1.png`).

### Planeado / pendiente
- Actualizar el título `"DEMON SOULS SURVIVAL"` y el caption `"Mi juego"` cuando se defina el nombre final.
- Hojas de sprites completas de Jhan (correr, saltar, agacharse, disparar) y enemigos biopunk (apoyados en dos brazos, paleta gris-roja, dentadura grande).
- Representación visual de Hope (pantalla agrietada con ojo asimétrico), diálogos y narrativa ambiental.
- Sistema de vehículos/aeronaves con integración de Hope.
- Apariciones de jugador, armas y enemigos definidas desde capas de objetos de Tiled (`objectgroup`).
- Nuevos niveles (hangares, bases subterráneas, exterior/espacio).
