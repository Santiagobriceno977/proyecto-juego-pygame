import os
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path
from unittest.mock import MagicMock, patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from hud import ALPHA_HUD, CAJA_ARMA_TAMANO, HUD
from main import Juego
from menu import ALPHA_ACTIVO, ALPHA_INACTIVO, Menu
from progreso import cargar_progreso, desbloquear_nivel, guardar_progreso


class ProgressTests(unittest.TestCase):
    def test_defaults_and_unlock_persistence(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "save.json"
            self.assertEqual(cargar_progreso(ruta), {1})
            desbloquear_nivel(2, ruta)
            self.assertEqual(cargar_progreso(ruta), {1, 2})
            # Nivel 1 permanece siempre desbloqueado aunque se guarde otra lista.
            guardar_progreso([3], ruta)
            self.assertEqual(cargar_progreso(ruta), {1, 3})

    def test_corrupted_save_falls_back_to_level_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "save.json"
            ruta.write_text("{json invalido", encoding="utf-8")
            self.assertEqual(cargar_progreso(ruta), {1})


class MenuAndFlowTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(pygame.quit)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.save_path = Path(self.tmp.name) / "save.json"
        for target, kwargs in (
            ("pygame.image.load", {"side_effect": lambda _: pygame.Surface((40, 40))}),
            ("pygame.mixer.music.load", {}),
            ("pygame.mixer.music.play", {}),
            ("pygame.mixer.music.stop", {}),
            ("pygame.key.get_pressed", {"return_value": defaultdict(bool)}),
            ("pygame.time.get_ticks", {"return_value": 1000}),
        ):
            mock = patch(target, **kwargs)
            result = mock.start()
            self.addCleanup(mock.stop)
            if target == "pygame.time.get_ticks":
                self.ticks = result
            elif target == "pygame.mixer.music.play":
                self.music_play = result
        self.game = Juego(ruta_save=self.save_path)

    def key(self, key):
        self.game.procesar_evento(pygame.event.Event(pygame.KEYDOWN, key=key))

    def test_ui_sfx_only_play_on_change_and_confirm(self):
        mover = MagicMock()
        confirmar = MagicMock()
        menu = Menu(800, 600, sonido_mover=mover, sonido_confirmar=confirmar)
        # No suena al crear ni al pasar el ratón por la misma opción ya activa.
        mover.play.assert_not_called()
        menu.actualizar(pygame.event.Event(pygame.MOUSEMOTION, pos=menu.botones[0].center))
        mover.play.assert_not_called()
        # Suena una sola vez al cambiar a otra opción.
        menu.actualizar(pygame.event.Event(pygame.MOUSEMOTION, pos=menu.botones[1].center))
        mover.play.assert_called_once()
        # Teclado también dispara el sonido de moverse.
        menu.actualizar(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))
        self.assertEqual(mover.play.call_count, 2)
        # Confirmar dispara ui_close.
        accion = menu.actualizar(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        self.assertEqual(accion, "SALIR")
        confirmar.play.assert_called_once()
        self.assertEqual(ALPHA_ACTIVO, 255)
        self.assertEqual(ALPHA_INACTIVO, 191)

    def test_locked_levels_show_question_marks_and_do_not_enter(self):
        self.game.cambiar_estado("NIVELES")
        etiquetas = [label for label, _ in self.game.menus["NIVELES"].opciones]
        self.assertEqual(etiquetas, ["VOLVER", "0. PRUEBA", "1. NIVEL UNO", "2. ???", "3. ???", "4. ???"])
        # Navegar a 2. ??? y confirmar no inicia partida.
        self.game.menus["NIVELES"].indice_seleccionado = 3
        self.key(pygame.K_RETURN)
        self.assertEqual(self.game.estado, "NIVELES")
        self.assertIsNone(self.game.partida)
        # Al desbloquear Nivel 2 en save.json, aparece su nombre.
        desbloquear_nivel(2, self.save_path)
        self.game.recargar_niveles()
        etiquetas = [label for label, _ in self.game.menus["NIVELES"].opciones]
        self.assertEqual(etiquetas[3], "2. NIVEL DOS")

    def test_controls_from_pause_returns_to_pause_without_music(self):
        self.key(pygame.K_RETURN)
        self.key(pygame.K_DOWN)
        self.key(pygame.K_RETURN)
        attempt = self.game.partida
        self.music_play.reset_mock()
        self.key(pygame.K_ESCAPE)
        self.assertEqual(self.game.estado, "PAUSA")
        self.key(pygame.K_DOWN)  # CONTROLES
        self.key(pygame.K_RETURN)
        self.assertEqual(self.game.estado, "CONTROLES")
        self.music_play.assert_not_called()
        self.game.dibujar()  # Superpuesto sobre partida pausada.
        self.key(pygame.K_RETURN)  # VOLVER
        self.assertEqual(self.game.estado, "PAUSA")
        self.assertIs(self.game.partida, attempt)
        self.assertIsNotNone(attempt.instante_pausa)
        self.music_play.assert_not_called()
        self.key(pygame.K_DOWN)
        self.key(pygame.K_RETURN)
        self.assertEqual(self.game.estado, "CONTROLES")
        self.key(pygame.K_ESCAPE)
        self.assertEqual(self.game.estado, "PAUSA")

    def test_pause_restart_resets_current_level(self):
        self.key(pygame.K_RETURN)
        self.key(pygame.K_DOWN)
        self.key(pygame.K_RETURN)
        old = self.game.partida
        old.jugador.vida = 40
        self.key(pygame.K_ESCAPE)
        self.key(pygame.K_DOWN)  # CONTROLES
        self.key(pygame.K_DOWN)  # REINICIAR
        self.key(pygame.K_RETURN)
        self.assertEqual(self.game.estado, "JUGANDO")
        self.assertIsNot(self.game.partida, old)
        self.assertEqual(self.game.partida.jugador.vida, 100)

    def test_weapon_indicator_follows_player_pauses_and_hides_after_1200ms(self):
        self.key(pygame.K_RETURN)
        self.key(pygame.K_DOWN)
        self.key(pygame.K_RETURN)
        attempt = self.game.partida
        arma = next(iter(attempt.grupo_armas))
        attempt.jugador.rect.topleft = arma.rect.topleft
        self.ticks.return_value = 2000
        self.key(pygame.K_e)
        self.assertIs(attempt.jugador.arma_equipada, arma)
        self.assertEqual(attempt.jugador.mostrar_arma_hasta, 3200)

        # Pausar 5000 ms congela el temporizador.
        self.ticks.return_value = 2500
        self.key(pygame.K_ESCAPE)
        self.ticks.return_value = 7500
        self.key(pygame.K_ESCAPE)
        self.assertEqual(attempt.jugador.mostrar_arma_hasta, 8200)

        # Renderiza en el borde izquierdo/superior sin salirse ni fallar.
        attempt.jugador.rect.topleft = (0, 2)
        hud = HUD()
        ventana = pygame.Surface((800, 600))
        hud.dibujar_indicador_arma(ventana, attempt.jugador, 0, 0)
        self.assertEqual(CAJA_ARMA_TAMANO, (44, 24))
        self.assertEqual(ALPHA_HUD, 128)

        # Después de los 1200 ms restantes deja de dibujarse.
        self.ticks.return_value = 8200
        ventana_antes = pygame.Surface((800, 600))
        ventana_despues = pygame.Surface((800, 600))
        hud.dibujar_indicador_arma(ventana_despues, attempt.jugador, 0, 0)
        self.assertEqual(pygame.image.tobytes(ventana_antes, "RGB"),
                         pygame.image.tobytes(ventana_despues, "RGB"))

    def test_hud_renders_no_weapon_and_reloading(self):
        self.key(pygame.K_RETURN)
        self.key(pygame.K_DOWN)
        self.key(pygame.K_RETURN)
        attempt = self.game.partida
        hud = HUD()
        ventana = pygame.Surface((800, 600))
        hud.dibujar(ventana, attempt.jugador)  # Sin arma: AMMO | --/--
        arma = next(iter(attempt.grupo_armas))
        attempt.jugador.arma_equipada = arma
        arma.iniciando_recarga = 1000
        hud.dibujar(ventana, attempt.jugador)  # Con RECARGANDO


if __name__ == "__main__":
    unittest.main()
