from pathlib import Path
import pygame
from fuentes import (
    ESPACIADO_CONTROLES,
    ESPACIADO_OPCIONES,
    ESPACIADO_TITULO,
    cargar_fuente,
    medir_texto_espaciado,
    renderizar_texto_espaciado,
)


BLANCO_HUESO = (240, 236, 224)
ALPHA_ACTIVO = 255          # 100% opacidad al seleccionar
ALPHA_INACTIVO = 191        # ~75% opacidad cuando no está seleccionada
MARGEN_TEXTO_X = 56         # Columna fija para que el texto no baile al moverse
BARRA_X = 44                # Barra vertical | a la izquierda de la opción activa
BARRA_ANCHO = 4
PASO_OPCION = 44


def _cargar_sonido_ui(ruta, volumen=0.4):
    if not pygame.mixer.get_init():
        return None
    try:
        sonido = pygame.mixer.Sound(str(ruta))
        sonido.set_volume(volumen)
        return sonido
    except (OSError, pygame.error):
        return None


class Menu:
    """Menú minimalista de solo texto con barra vertical, opacidad y sonidos UI."""

    def __init__(
        self, ancho, alto, titulo="DEMON SOULS SURVIVAL",
        opciones=(("INICIAR PARTIDA", "JUGAR"), ("CONTROLES", "CONTROLES"), ("SALIR", "SALIR")),
        subtitulo="",
        controles=False,
        sonido_mover=None,
        sonido_confirmar=None,
    ):
        self.controles = controles
        raiz = Path(__file__).resolve().parent
        assets_ui = raiz / "assets" / "ui"
        assets_sonidos = raiz / "assets" / "sounds"
        self.fondo = pygame.transform.scale(
            pygame.image.load(str(assets_ui / "menu_background.png")).convert(), (ancho, alto)
        )
        self.sonido_mover = sonido_mover if sonido_mover is not None else _cargar_sonido_ui(
            assets_sonidos / "ui_open.wav", volumen=0.35
        )
        self.sonido_confirmar = sonido_confirmar if sonido_confirmar is not None else _cargar_sonido_ui(
            assets_sonidos / "ui_close.wav", volumen=0.4
        )
        self.ancho = ancho
        self.alto = alto
        self.titulo = titulo
        self.opciones = tuple(opciones)
        self.subtitulo = subtitulo
        self.indice_seleccionado = 0
        self.fuente_titulo = cargar_fuente(36)
        self.fuente_opciones = cargar_fuente(21)
        self.fuente_ayuda = cargar_fuente(21)
        self.botones = []
        self._recalcular_botones()

    def _inicio_opciones_y(self):
        altura_bloque = max(1, len(self.opciones)) * PASO_OPCION
        margen_inferior = 44
        if self.controles:
            return self.alto - margen_inferior - altura_bloque
        return min(self.alto - margen_inferior - altura_bloque, max(220, self.alto - 290))

    def _recalcular_botones(self):
        y_inicial = self._inicio_opciones_y()
        self.botones = []
        for indice, (etiqueta, _) in enumerate(self.opciones):
            texto_ancho, texto_alto = medir_texto_espaciado(
                self.fuente_opciones, etiqueta, ESPACIADO_OPCIONES
            )
            y = y_inicial + indice * PASO_OPCION
            rect = pygame.Rect(BARRA_X - 8, y - 4, max(80, texto_ancho + (MARGEN_TEXTO_X - BARRA_X) + 20),
                               texto_alto + 8)
            self.botones.append(rect)

    def establecer_opciones(self, opciones):
        """Actualiza la lista de opciones conservando un índice válido."""
        self.opciones = tuple(opciones)
        if self.opciones:
            self.indice_seleccionado = min(self.indice_seleccionado, len(self.opciones) - 1)
        else:
            self.indice_seleccionado = 0
        self._recalcular_botones()

    def reiniciar_seleccion(self):
        self.indice_seleccionado = 0

    def _cambiar_indice(self, nuevo_indice):
        if nuevo_indice != self.indice_seleccionado:
            self.indice_seleccionado = nuevo_indice
            if self.sonido_mover:
                self.sonido_mover.play()

    def _confirmar(self):
        if not self.opciones:
            return None
        if self.sonido_confirmar:
            self.sonido_confirmar.play()
        return self.opciones[self.indice_seleccionado][1]

    def actualizar(self, evento):
        if not self.opciones:
            return None
        if evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_UP, pygame.K_w):
                self._cambiar_indice((self.indice_seleccionado - 1) % len(self.opciones))
            elif evento.key in (pygame.K_DOWN, pygame.K_s):
                self._cambiar_indice((self.indice_seleccionado + 1) % len(self.opciones))
            elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return self._confirmar()
        elif evento.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            for indice, rect in enumerate(self.botones):
                if rect.collidepoint(evento.pos):
                    self._cambiar_indice(indice)
                    if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                        return self._confirmar()
                    break
        return None

    def _render_texto_alpha(self, fuente, texto, alpha, color=BLANCO_HUESO, sombra=True, espaciado=0):
        imagen = renderizar_texto_espaciado(fuente, texto, color, espaciado)
        if sombra:
            capa = pygame.Surface((imagen.get_width() + 2, imagen.get_height() + 2), pygame.SRCALPHA)
            negro = renderizar_texto_espaciado(fuente, texto, (0, 0, 0), espaciado)
            capa.blit(negro, (2, 2))
            capa.blit(imagen, (0, 0))
            imagen = capa
        imagen.set_alpha(alpha)
        return imagen

    def dibujar(self, superficie, superpuesto=False):
        if superpuesto:
            velo = pygame.Surface((self.ancho, self.alto), pygame.SRCALPHA)
            velo.fill((12, 14, 18, 175))
            superficie.blit(velo, (0, 0))
        else:
            superficie.blit(self.fondo, (0, 0))
            # Oscurecimiento sutil para asegurar lectura del texto sin cajas ni marcos.
            velo = pygame.Surface((self.ancho, self.alto), pygame.SRCALPHA)
            velo.fill((6, 8, 12, 120))
            superficie.blit(velo, (0, 0))

        # Título centrado arriba con línea horizontal de subrayado.
        if self.titulo:
            titulo_img = self._render_texto_alpha(
                self.fuente_titulo, self.titulo, ALPHA_ACTIVO, espaciado=ESPACIADO_TITULO
            )
            titulo_rect = titulo_img.get_rect(midtop=(self.ancho // 2, 42))
            superficie.blit(titulo_img, titulo_rect)
            linea_y = titulo_rect.bottom - 5
            pygame.draw.line(
                superficie, BLANCO_HUESO,
                (titulo_rect.left - 8, linea_y), (titulo_rect.right + 8, linea_y), 3,
            )

        if self.subtitulo:
            sub_img = self._render_texto_alpha(
                self.fuente_ayuda, self.subtitulo, ALPHA_INACTIVO, espaciado=ESPACIADO_CONTROLES
            )
            superficie.blit(sub_img, sub_img.get_rect(midtop=(self.ancho // 2, 118)))

        if self.controles:
            filas = (
                ("A / D  o  FLECHAS IZQ / DER", "MOVERSE"),
                ("ESPACIO  o  FLECHA ARRIBA", "SALTAR"),
                ("S  o  FLECHA ABAJO", "AGACHARSE"),
                ("F", "DISPARAR"),
                ("R", "RECARGAR"),
                ("E", "RECOGER ARMA"),
                ("1 / 2 / 3", "CAMBIAR ARMA"),
                ("ESC", "PAUSAR / REANUDAR"),
            )
            y_filas = 152
            for i, (tecla, accion) in enumerate(filas):
                tecla_img = self._render_texto_alpha(
                    self.fuente_ayuda, tecla, ALPHA_ACTIVO, espaciado=ESPACIADO_CONTROLES
                )
                accion_img = self._render_texto_alpha(
                    self.fuente_ayuda, accion, ALPHA_INACTIVO, espaciado=ESPACIADO_CONTROLES
                )
                y = y_filas + i * 36
                superficie.blit(tecla_img, (MARGEN_TEXTO_X, y))
                superficie.blit(accion_img, (420, y))

        y_inicial = self._inicio_opciones_y()
        for indice, (etiqueta, _) in enumerate(self.opciones):
            activo = indice == self.indice_seleccionado
            alpha = ALPHA_ACTIVO if activo else ALPHA_INACTIVO
            y = y_inicial + indice * PASO_OPCION
            img = self._render_texto_alpha(
                self.fuente_opciones, etiqueta, alpha, espaciado=ESPACIADO_OPCIONES
            )
            superficie.blit(img, (MARGEN_TEXTO_X, y))
            if activo:
                alto_texto = max(14, self.fuente_opciones.size(etiqueta)[1] - 12)
                barra_y = y + (self.fuente_opciones.size(etiqueta)[1] - alto_texto) // 2
                pygame.draw.rect(
                    superficie, BLANCO_HUESO,
                    pygame.Rect(BARRA_X, barra_y, BARRA_ANCHO, alto_texto),
                )
