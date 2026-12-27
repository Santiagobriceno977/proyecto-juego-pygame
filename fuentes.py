from pathlib import Path

import pygame


DIRECTORIO_FUENTES = Path(__file__).resolve().parent / "assets" / "fonts"

# ============================================================
#   ESPACIADO ENTRE LETRAS (en píxeles extra entre caracteres)
# ============================================================
# Cambia estos valores para ajustar el aire entre letras.
ESPACIADO_TITULO = 4
ESPACIADO_OPCIONES = 4
ESPACIADO_CONTROLES = 2
ESPACIADO_HUD = 2


def cargar_fuente(tamano, retro=False):
    """Carga las fuentes OFL incluidas en el juego, sin instalarlas en el sistema."""
    nombre = "VT323-Regular.ttf" if retro else "BigShouldersDisplay-Medium.ttf"
    return pygame.font.Font(str(DIRECTORIO_FUENTES / nombre), tamano)


def medir_texto_espaciado(fuente, texto, espaciado=0):
    """Calcula (ancho, alto) de un texto con espaciado adicional entre letras."""
    if not texto or espaciado <= 0:
        return fuente.size(texto)
    ancho = sum(fuente.size(ch)[0] for ch in texto) + max(0, len(texto) - 1) * espaciado
    return (ancho, fuente.get_height())


def renderizar_texto_espaciado(fuente, texto, color, espaciado=0):
    """Renderiza texto con espaciado adicional entre letras sobre fondo transparente."""
    if not texto or espaciado <= 0:
        return fuente.render(texto, True, color).convert_alpha()
    glifos = [fuente.render(ch, True, color).convert_alpha() for ch in texto]
    ancho = sum(g.get_width() for g in glifos) + max(0, len(glifos) - 1) * espaciado
    alto = max((g.get_height() for g in glifos), default=fuente.get_height())
    superficie = pygame.Surface((max(1, ancho), max(1, alto)), pygame.SRCALPHA)
    x = 0
    for glifo in glifos:
        superficie.blit(glifo, (x, 0))
        x += glifo.get_width() + espaciado
    return superficie
