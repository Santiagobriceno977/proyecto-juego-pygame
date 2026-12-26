# Guía técnica para asistentes de IA

Antes de proponer cambios de historia, arte, títulos o mecánicas, lee [`docs/LORE_Y_GDD.md`](docs/LORE_Y_GDD.md). No asumas que el juego es sobre demonios: el lore está en transición hacia humanos mutados y ciencia ficción / horror corporal, y la naturaleza real del meteorito no debe revelarse al principio.

## Convenciones y arquitectura

- **Lenguaje y motor:** Python + Pygame. Sin dependencias externas adicionales (incluyendo el cargador Tiled, que usa `xml.etree.ElementTree`).
- **Armas (`config.py`):** Fuente única de verdad mediante `WeaponStats` y `ARMAS_STATS`. Para añadir o balancear un arma, editar `config.py`.
- **Hitboxes separadas de sprites:**
  - Jugador y enemigos conservan colisión de `32 × 48` px (`32 × 24` px al agacharse).
  - Las hojas de sprites provisionales miden `384 × 64` px (6 fotogramas de `64 × 64` px) y se dibujan alineadas por los pies (`midbottom`).
- **Pausa:** Los temporizadores de combate y animaciones deben pausarse junto con la partida (usar conteo de ticks de actualización o compensar `duracion` en `Partida.reanudar()`).
- **Dos configuraciones de suelo activas:**
  - `Nivel 01 · Tierra` (`assets/maps/nivel_01.tmx`): `100 × 19` tiles de `32 × 32` px (`3200 × 608` px). Las 3 filas inferiores forman **96 px** de suelo (`suelo_base.tsx` arriba, `tierra.tsx` abajo). `camara_y` compensa los `8 px` extra respecto a `600 px`.
  - `Nivel de prueba` (`levels/nivel_prueba.py`): conserva `ALTO_SUELO = 128` (`Y_SUELO = 472`) en `config.py`.
  - Las apariciones usan `superficie_en(rect)` en Tiled y `suelo.rect.top` en el nivel de prueba.

## Limitaciones y deuda técnica conocida

- `levels/tiled_map.py` solo admite mapas ortogonales finitos con capas de tiles CSV y colisiones rectangulares por tileset; rechaza `objectgroup`, `group`, `imagelayer`, tiles girados/volteados y animaciones.
- `partida.py` reutiliza `ZONAS_ENEMIGOS` de `levels/nivel_prueba.py` también para `nivel_01.tmx`.
- `Bullet.update()` en `entities/weapons/base.py` usa `ANCHO_MUNDO` global (`3200`) en vez del ancho dinámico del mapa.
- `entities/enemies/wave_manager.py` es código legado de oleadas de prueba y **no se usa** en `partida.py`.
- `entities/enemies/enemy_draw.py` dibuja temporalmente un cuerpo bípedo en tonos gris-beige; no representa el diseño final biopunk apoyado en dos brazos.
- En `entities/player.py`, caer fuera del mapa (`rect.top > alto_pantalla`) teletransporta al jugador a `(100, 100)`.
- `assets/ui/menu_background.png` y `menu_button.png` son parte de la UI actual (botones de `240 × 40`).
- `.idea/` y algunos `__pycache__/*.pyc` quedaron versionados en Git antes de `.gitignore`; no modificarlos salvo que se pida limpieza explícita.

## Flujo de trabajo y pruebas

- Trabajar en español (nombres de PR, commits y documentación).
- No hacer cambios destructivos ni eliminar archivos legados sin confirmación.
- Ejecutar pruebas antes de finalizar cambios de código:
  ```bash
  python -m unittest discover -s tests
  ```
