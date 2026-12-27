import pygame
from config import ANCHO_PANTALLA, ALTO_PANTALLA, FPS
from menu import Menu
from partida import Partida
from levels.tiled_map import MAPA_01
from progreso import RUTA_SAVE, cargar_progreso


CATALOGO_NIVELES = (
    (1, "NIVEL UNO", MAPA_01),
    (2, "NIVEL DOS", None),
    (3, "NIVEL TRES", None),
    (4, "NIVEL CUATRO", None),
)


class Juego:
    """Controla las pantallas; solo JUGANDO actualiza la partida."""

    def __init__(self, ruta_save=RUTA_SAVE):
        pygame.init()
        self.ventana = pygame.display.set_mode((ANCHO_PANTALLA, ALTO_PANTALLA))
        pygame.display.set_caption("Mi juego")
        self.reloj = pygame.time.Clock()
        self.activo = True
        self.estado = "MENU"
        self.partida = None
        self.ruta_nivel = None
        self.ruta_save = ruta_save
        self.origen_controles = "MENU"
        self.niveles_desbloqueados = cargar_progreso(self.ruta_save)
        self.rutas_niveles = {numero: ruta for numero, _, ruta in CATALOGO_NIVELES}
        self.menus = {
            "MENU": Menu(ANCHO_PANTALLA, ALTO_PANTALLA),
            "CONTROLES": Menu(
                ANCHO_PANTALLA, ALTO_PANTALLA, "CONTROLES",
                (("VOLVER", "VOLVER_CONTROLES"),),
                controles=True,
            ),
            "NIVELES": Menu(
                ANCHO_PANTALLA, ALTO_PANTALLA, "¿DÓNDE NOS QUEDAMOS?",
                self._construir_opciones_niveles(),
            ),
            "PAUSA": Menu(
                ANCHO_PANTALLA, ALTO_PANTALLA, "PAUSA",
                (
                    ("REANUDAR", "REANUDAR"),
                    ("CONTROLES", "CONTROLES_PAUSA"),
                    ("REINICIAR", "INICIAR"),
                    ("SALIR", "NIVELES"),
                ),
            ),
            "GAME_OVER": Menu(
                ANCHO_PANTALLA, ALTO_PANTALLA, "GAME OVER",
                (("REINICIAR", "INICIAR"), ("EXIT", "NIVELES")),
            ),
        }
        self._musica_menu_cargada = False
        self._musica_menu_activa = False
        if pygame.mixer.get_init():
            try:
                pygame.mixer.music.load("assets/sounds/background_music.ogg")
                pygame.mixer.music.set_volume(0.5)
                self._musica_menu_cargada = True
            except (pygame.error, FileNotFoundError) as error:
                print(f"No se pudo cargar la música de fondo: {error}")
        self._actualizar_musica_menu()

    def _construir_opciones_niveles(self):
        opciones = [("VOLVER", "MENU"), ("0. PRUEBA", "INICIAR_PRUEBA")]
        for numero, nombre, ruta in CATALOGO_NIVELES:
            if numero in self.niveles_desbloqueados and ruta is not None:
                opciones.append((f"{numero}. {nombre}", f"INICIAR_NIVEL:{numero}"))
            elif numero in self.niveles_desbloqueados:
                opciones.append((f"{numero}. {nombre}", "BLOQUEADO"))
            else:
                opciones.append((f"{numero}. ???", "BLOQUEADO"))
        return tuple(opciones)

    def recargar_niveles(self):
        self.niveles_desbloqueados = cargar_progreso(self.ruta_save)
        self.menus["NIVELES"].establecer_opciones(self._construir_opciones_niveles())

    def _debe_sonar_musica_menu(self):
        if self.estado in ("MENU", "NIVELES"):
            return True
        return self.estado == "CONTROLES" and self.origen_controles == "MENU"

    def _actualizar_musica_menu(self):
        if not pygame.mixer.get_init() or not self._musica_menu_cargada:
            return
        if self._debe_sonar_musica_menu():
            if not self._musica_menu_activa:
                pygame.mixer.music.play(-1)
                self._musica_menu_activa = True
        elif self._musica_menu_activa:
            pygame.mixer.music.stop()
            self._musica_menu_activa = False

    def _silenciar_partida(self):
        if pygame.mixer.get_init():
            pygame.mixer.pause()

    def _restaurar_audio(self, descartar=False):
        if pygame.mixer.get_init():
            if descartar:
                pygame.mixer.stop()
            pygame.mixer.unpause()

    def cambiar_estado(self, estado):
        if estado == "NIVELES":
            self.recargar_niveles()
        self.estado = estado
        self._actualizar_musica_menu()
        if estado in self.menus:
            self.menus[estado].reiniciar_seleccion()

    def iniciar_partida(self):
        # Una instancia nueva restablece jugador, inventario, mapa y encuentros.
        self.partida = Partida(self.ruta_nivel)
        self._restaurar_audio(descartar=True)
        self.cambiar_estado("JUGANDO")

    def pausar(self):
        if self.estado == "JUGANDO":
            self.partida.pausar()
            self._silenciar_partida()
            self.cambiar_estado("PAUSA")

    def reanudar(self):
        if self.estado == "PAUSA":
            self.partida.reanudar()
            self._restaurar_audio()
            self.cambiar_estado("JUGANDO")

    def volver_al_selector(self):
        self.partida = None
        self.origen_controles = "MENU"
        self._restaurar_audio(descartar=True)
        self.cambiar_estado("NIVELES")

    def _volver_de_controles(self):
        destino = self.origen_controles
        self.cambiar_estado(destino)

    def procesar_evento(self, evento):
        if evento.type == pygame.QUIT:
            self.activo = False
            return
        if evento.type == pygame.WINDOWFOCUSLOST:
            self.pausar()
            return
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
            if self.estado == "JUGANDO":
                self.pausar()
            elif self.estado == "PAUSA":
                self.reanudar()
            elif self.estado == "GAME_OVER":
                self.volver_al_selector()
            elif self.estado == "CONTROLES":
                self._volver_de_controles()
            elif self.estado == "NIVELES":
                self.cambiar_estado("MENU")
            return

        if self.estado == "JUGANDO":
            self.partida.procesar_evento(evento)
            return

        accion = self.menus[self.estado].actualizar(evento)
        if accion == "JUGAR":
            self.cambiar_estado("NIVELES")
        elif accion == "CONTROLES":
            self.origen_controles = "MENU"
            self.cambiar_estado("CONTROLES")
        elif accion == "CONTROLES_PAUSA":
            self.origen_controles = "PAUSA"
            self.cambiar_estado("CONTROLES")
        elif accion == "VOLVER_CONTROLES":
            self._volver_de_controles()
        elif accion == "INICIAR_PRUEBA":
            self.ruta_nivel = None
            self.iniciar_partida()
        elif accion and accion.startswith("INICIAR_NIVEL:"):
            numero = int(accion.split(":", 1)[1])
            ruta = self.rutas_niveles.get(numero)
            if numero in self.niveles_desbloqueados and ruta is not None:
                self.ruta_nivel = ruta
                self.iniciar_partida()
        elif accion == "INICIAR":
            self.iniciar_partida()
        elif accion == "REANUDAR":
            self.reanudar()
        elif accion == "NIVELES":
            self.volver_al_selector()
        elif accion == "MENU":
            self.cambiar_estado("MENU")
        elif accion == "BLOQUEADO":
            return
        elif accion == "SALIR":
            self.activo = False

    def actualizar(self):
        if self.estado == "JUGANDO":
            self.partida.actualizar()
            if self.partida.jugador.vida <= 0:
                self._silenciar_partida()
                self.cambiar_estado("GAME_OVER")

    def dibujar(self):
        en_partida = self.estado in ("JUGANDO", "PAUSA", "GAME_OVER") or (
            self.estado == "CONTROLES" and self.origen_controles == "PAUSA"
        )
        if en_partida and self.partida is not None:
            self.partida.dibujar(self.ventana)
        if self.estado in self.menus:
            superpuesto = self.estado in ("PAUSA", "GAME_OVER") or (
                self.estado == "CONTROLES" and self.origen_controles == "PAUSA"
            )
            self.menus[self.estado].dibujar(self.ventana, superpuesto=superpuesto)

    def ejecutar(self):
        try:
            while self.activo:
                for evento in pygame.event.get():
                    self.procesar_evento(evento)
                    if not self.activo:
                        break
                if not self.activo:
                    break
                self.actualizar()
                self.dibujar()
                pygame.display.flip()
                self.reloj.tick(FPS)
        finally:
            pygame.quit()


if __name__ == "__main__":
    Juego().ejecutar()
