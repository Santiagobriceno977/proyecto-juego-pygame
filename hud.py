import pygame
from fuentes import ESPACIADO_HUD, cargar_fuente, renderizar_texto_espaciado


BLANCO_HUESO = (240, 236, 224)
BORDE_OSCURO = (20, 22, 26)
ALPHA_HUD = 128                 # 50% opacidad para no tapar la acción
CAJA_ARMA_TAMANO = (44, 24)     # Margen interno alrededor del sprite real 32×16
CAJA_ARMA_COLOR = (55, 58, 64, 215)
ALTO_SPRITE_PERSONAJE = 64      # Hojas de sprites 64×64 alineadas por los pies


class HUD:
    """HUD minimalista de solo texto al 50% e indicador flotante de arma."""

    def __init__(self):
        self.fuente = cargar_fuente(20)
        self.fuente_estado = cargar_fuente(18)

    @staticmethod
    def _porcentaje(valor, maximo):
        return round(max(0, min(1, valor / maximo)) * 100) if maximo > 0 else 0

    @staticmethod
    def _render_con_borde(fuente, texto, color=BLANCO_HUESO, borde=BORDE_OSCURO, espaciado=ESPACIADO_HUD):
        base = renderizar_texto_espaciado(fuente, texto, color, espaciado)
        contorno = renderizar_texto_espaciado(fuente, texto, borde, espaciado)
        superficie = pygame.Surface((base.get_width() + 2, base.get_height() + 2), pygame.SRCALPHA)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            superficie.blit(contorno, (1 + dx, 1 + dy))
        superficie.blit(base, (1, 1))
        return superficie

    def dibujar(self, ventana, jugador):
        hp = f"{self._porcentaje(jugador.vida, jugador.vida_maxima)}%"
        ap = f"{self._porcentaje(jugador.blindaje, jugador.blindaje_maximo)}%"
        arma = jugador.arma_equipada
        ammo = f"{arma.balas_en_cargador}/{arma.municion_total}" if arma else "--/--"
        recargando = bool(arma and arma.iniciando_recarga > 0)

        filas = (("HP", hp), ("AP", ap), ("AMMO", ammo))
        paso = 24
        col_sep = 66
        col_val = 78
        alto_total = paso * len(filas) + (28 if recargando else 4)
        capa = pygame.Surface((260, alto_total), pygame.SRCALPHA)

        for indice, (etiqueta, valor) in enumerate(filas):
            y = indice * paso
            capa.blit(self._render_con_borde(self.fuente, etiqueta), (0, y))
            capa.blit(self._render_con_borde(self.fuente, "|"), (col_sep, y))
            capa.blit(self._render_con_borde(self.fuente, valor), (col_val, y))

        if recargando:
            estado = self._render_con_borde(self.fuente_estado, "RECARGANDO")
            capa.blit(estado, (0, len(filas) * paso))

        # Aplicar opacidad al 50% al bloque completo para evitar doble transparencia.
        capa.set_alpha(ALPHA_HUD)
        ventana.blit(capa, (24, 18))

    def dibujar_indicador_arma(self, ventana, jugador, camara_x=0, camara_y=0):
        """Muestra el sprite real del arma (32×16) dentro de un cuadro 44×24 sobre el jugador."""
        arma = jugador.arma_equipada
        if arma is None or pygame.time.get_ticks() >= jugador.mostrar_arma_hasta:
            return

        caja_w, caja_h = CAJA_ARMA_TAMANO
        tri_ancho, tri_alto = 12, 8
        espacio = 4
        margen_pantalla = 4

        centro_x = jugador.rect.centerx - camara_x
        alto_visual = jugador.rect.height if jugador.agachado else max(
            jugador.rect.height, ALTO_SPRITE_PERSONAJE
        )
        top_jugador = jugador.rect.bottom - alto_visual - camara_y

        tri_base_y = top_jugador - 6 - tri_alto
        caja_x = round(centro_x - caja_w / 2)
        caja_y = round(tri_base_y - espacio - caja_h)

        # Evitar que el indicador salga por los bordes de la ventana.
        ancho_v, alto_v = ventana.get_size()
        caja_x = max(margen_pantalla, min(caja_x, ancho_v - caja_w - margen_pantalla))
        caja_y = max(margen_pantalla, min(caja_y, alto_v - caja_h - espacio - tri_alto - margen_pantalla))

        caja = pygame.Surface(CAJA_ARMA_TAMANO, pygame.SRCALPHA)
        caja.fill(CAJA_ARMA_COLOR)
        sprite = getattr(arma, "image", None)
        if sprite is not None:
            # Tamaño real del sprite (32×16 px), sin reescalar.
            caja.blit(sprite, sprite.get_rect(center=(caja_w // 2, caja_h // 2)))
        ventana.blit(caja, (caja_x, caja_y))

        tri_cx = caja_x + caja_w // 2
        tri_top = caja_y + caja_h + espacio
        puntos = (
            (tri_cx - tri_ancho // 2, tri_top),
            (tri_cx + tri_ancho // 2, tri_top),
            (tri_cx, tri_top + tri_alto),
        )
        pygame.draw.polygon(ventana, BLANCO_HUESO, puntos)
