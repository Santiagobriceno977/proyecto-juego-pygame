import os
import unittest
from collections import defaultdict
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
import pygame
from entities.sprite_animation import CicloSprites, DIRECTORIO
from entities.player import Player
from entities.enemies.enemy import Enemy
from entities.game_platform import Platform
from levels.tiled_map import MAPA_01
from partida import Partida


class SpriteAnimationTests(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((800, 600))
        self.addCleanup(pygame.quit)
        self.floor = pygame.sprite.Group(Platform(0, 200, 1000, 96))
        self.player = Player(100, 152, 800, 600)
        self.player.en_suelo = True
        keys = patch('pygame.key.get_pressed', return_value=defaultdict(bool))
        keys.start()
        self.addCleanup(keys.stop)

    def test_original_pixels_and_six_frames_preserved(self):
        for name in ('jugador_idle.png', 'enemigo1.png'):
            with self.subTest(name=name):
                cycle = CicloSprites(name)
                sheet = pygame.image.load(str(DIRECTORIO / name))
                self.assertEqual(len(cycle.frames), 6)
                for i, frame in enumerate(cycle.frames):
                    self.assertEqual(frame.get_size(), (64, 64))
                    self.assertEqual(pygame.image.tobytes(frame, 'RGBA'),
                                     pygame.image.tobytes(sheet.subsurface((i*64, 0, 64, 64)), 'RGBA'))

    def test_cycle_advances_and_loops_without_wall_clock(self):
        cycle = self.player.animacion_idle
        first = cycle.imagen(True)
        for _ in range(10):
            cycle.avanzar(True)
        self.assertIs(cycle.imagen(True), cycle.frames[1])
        for _ in range(50):
            cycle.avanzar(True)
        self.assertIs(cycle.imagen(True), first)

    def test_idle_only_when_standing_still_on_ground(self):
        for _ in range(10):
            self.player.update(self.floor)
        self.assertTrue(self.player.en_reposo())
        self.assertEqual(self.player.animacion_idle.ticks, 10)
        for key in (pygame.K_d, pygame.K_SPACE, pygame.K_s):
            with self.subTest(key=key):
                player = Player(100, 152, 800, 600)
                player.en_suelo = True
                with patch('pygame.key.get_pressed', return_value=defaultdict(bool, {key: True})):
                    player.update(self.floor)
                self.assertFalse(player.en_reposo())
                self.assertEqual(player.animacion_idle.ticks, 0)
                self.assertEqual(player.rect.width, 32)
                self.assertEqual(player.rect.height, 24 if key == pygame.K_s else 48)
        self.player.vida = 0
        self.assertFalse(self.player.en_reposo())

    def test_player_sprite_is_anchored_to_feet_with_camera(self):
        canvas = pygame.Surface((800, 600), pygame.SRCALPHA)
        original = self.player.rect.copy()
        self.player.dibujar(canvas, 20, 8)
        bounds = canvas.get_bounding_rect()
        self.assertEqual(bounds.bottom, self.player.rect.bottom - 8)
        self.assertEqual(self.player.rect, original)
        self.assertEqual(bounds.height, 64)

    def test_facing_and_enemy_patrol_then_procedural_chase(self):
        enemy = Enemy(500, 152)
        bounds = enemy.rect.copy()
        self.assertIs(enemy.image, enemy.animacion_caminar.espejos[0])
        enemy.mirando_derecha = False
        enemy._dibujar_pose()
        self.assertIs(enemy.image, enemy.animacion_caminar.frames[0])
        for _ in range(8):
            enemy.update(self.floor, self.player)
        self.assertEqual(enemy.animacion_caminar.ticks, 8)
        self.assertEqual(enemy.image.get_size(), (64, 64))
        self.assertEqual(enemy.rect.size, bounds.size)
        enemy.recibir_daño(10, pygame.sprite.Group(), bala_x=enemy.rect.centerx)
        self.assertIs(enemy.image, enemy.imagen_provisional)
        for _ in range(enemy.TAMBALEO + 1):
            enemy.update(self.floor, self.player)
        self.assertEqual(enemy.accion, 'CORRER')
        self.assertIs(enemy.image, enemy.imagen_provisional)
        # Dibujar otras poses nunca escribe sobre los fotogramas originales.
        reference = pygame.image.load(str(DIRECTORIO / 'enemigo1.png')).subsurface((0,0,64,64))
        self.assertEqual(pygame.image.tobytes(enemy.animacion_caminar.frames[0], 'RGBA'),
                         pygame.image.tobytes(reference, 'RGBA'))

    def test_missing_or_invalid_sheet_keeps_placeholder(self):
        for result in ('missing', 'invalid'):
            with self.subTest(result=result):
                kwargs = ({'side_effect': FileNotFoundError('missing')} if result == 'missing'
                          else {'return_value': pygame.Surface((20, 20))})
                with patch('pygame.image.load', **kwargs):
                    player = Player(100,152,800,600)
                    enemy = Enemy(500,152)
                self.assertIsNone(player.animacion_idle.imagen(True))
                self.assertIs(enemy.image, enemy.imagen_provisional)

    def test_pause_freezes_both_cycles_and_resume_continues(self):
        game = Partida(MAPA_01)
        enemy = Enemy(600, 464)
        game.grupo_enemigos.add(enemy)
        for _ in range(12):
            game.actualizar()
        self.assertGreater(game.jugador.animacion_idle.ticks, 0)
        self.assertGreater(enemy.animacion_caminar.ticks, 0)
        game.pausar()
        before = (game.jugador.animacion_idle.ticks, enemy.animacion_caminar.ticks)
        for _ in range(60):
            game.actualizar()
            game.dibujar(pygame.display.get_surface())
        self.assertEqual(before, (game.jugador.animacion_idle.ticks, enemy.animacion_caminar.ticks))
        game.reanudar()
        game.actualizar()
        self.assertEqual(game.jugador.animacion_idle.ticks, before[0] + 1)
        self.assertEqual(enemy.animacion_caminar.ticks, before[1] + 1)


if __name__ == '__main__':
    unittest.main()
