# Proyecto Juego Pygame (título provisional)

Shooter-plataformas 2D de **ciencia ficción y horror corporal** desarrollado con Python y Pygame.

> **Nota sobre el título:** En el código actual (`menu.py`) el menú todavía muestra `"DEMON SOULS SURVIVAL"` como título heredado de una versión previa. Consulta [`docs/LORE_Y_GDD.md`](docs/LORE_Y_GDD.md) para la dirección narrativa actual.

## Documentación del proyecto

- [`docs/LORE_Y_GDD.md`](docs/LORE_Y_GDD.md): Historia, personajes (Jhan y Hope), decisiones en revisión, dirección artística y estado de cada mecánica (implementado vs. planeado).
- [`AGENTS.md`](AGENTS.md): Contexto técnico, reglas de arquitectura y convenciones para asistentes de IA y colaboradores.
- [`docs/enemigos_basicos.md`](docs/enemigos_basicos.md): Comportamiento y constantes del enemigo básico actual.
- [`assets/maps/README.md`](assets/maps/README.md): Reglas y limitaciones del cargador de mapas de Tiled.
- [`assets/sprites/README.md`](assets/sprites/README.md): Formato y comportamiento de las hojas de sprites provisionales.

## Requisitos y ejecución

No hay `requirements.txt` todavía; la única dependencia externa es `pygame`.

```bash
python main.py
```

## Pruebas

Las pruebas usan `unittest` y fuerzan `SDL_VIDEODRIVER=dummy` / `SDL_AUDIODRIVER=dummy`:

```bash
python -m unittest discover -s tests
```

## Controles

| Tecla | Acción |
| --- | --- |
| `A / D` o flechas `← / →` | Moverse |
| `Espacio` o flecha `↑` | Saltar |
| `S` o flecha `↓` | Agacharse |
| `F` | Disparar |
| `R` | Recargar |
| `E` | Recoger arma |
| `1 / 2 / 3` | Cambiar arma (Pistola / Escopeta / Metralleta) |
| `Esc` | Pausar / reanudar / volver |

## Estructura principal

```text
main.py                 # Máquina de estados (menús, pausa, juego, game over)
menu.py                 # Menús reutilizables con teclado y ratón
partida.py              # Estado y bucle de una partida activa
hud.py                  # Panel superior ámbar de Hope
config.py               # Constantes globales y stats de armas (fuente única)
input_handler.py        # Eventos de teclado y disparo continuo
fuentes.py              # Carga de VT323 y Rajdhani desde assets/fonts/
entities/               # Jugador, armas, drops, plataformas y enemigos
levels/                 # Nivel de prueba y cargador Tiled (nivel_01.tmx)
assets/                 # Fondos, fuentes, ítems, mapas, sonidos y sprites
tests/                  # Pruebas unitarias
```
