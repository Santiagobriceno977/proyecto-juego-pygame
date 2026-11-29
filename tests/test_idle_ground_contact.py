import os
import unittest
from collections import defaultdict
from unittest.mock import patch, Mock

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
import pygame
from entities.player import Player
from entities.game_platform import Platform


class TruncatingRect(pygame.Rect):
    """Reproduce el redondeo de desplazamientos fraccionarios hacia cero."""
    @property
    def y(self):
        return pygame.Rect.y.__get__(self)

    @y.setter
    def y(self, value):
        pygame.Rect.y.__set__(self, int(value))


class IdleGroundContactTests(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((800, 600))
        self.addCleanup(pygame.quit)
        keys = patch('pygame.key.get_pressed', return_value=defaultdict(bool))
        keys.start()
        self.addCleanup(keys.stop)
        self.platform = Platform(0, 200, 160, 32)
        self.platforms = pygame.sprite.Group(self.platform)
        self.player = Player(50, 152, 800, 600)
        self.player.en_suelo = True

    def test_idle_never_returns_to_placeholder_with_fractional_gravity(self):
        for rect_type, gravity in ((pygame.Rect, 0.1), (TruncatingRect, 0.5), (pygame.Rect, 0.5)):
            with self.subTest(rect_type=rect_type.__name__, gravity=gravity):
                player = Player(50, 152, 800, 600)
                player.rect = rect_type(player.rect)
                player.gravedad = gravity
                canvas = Mock()
                for tick in range(240):
                    player.update(self.platforms)
                    self.assertTrue(player.en_reposo())
                    self.assertEqual(player.rect.bottom, 200)
                    self.assertEqual(player.animacion_idle.ticks, (tick + 1) % 60)
                    player.dibujar(canvas)
                    self.assertIs(canvas.blit.call_args.args[0], player.animacion_idle.imagen(True))

    def test_jump_leaves_idle_immediately_and_landing_restores_it(self):
        with patch('pygame.key.get_pressed', return_value=defaultdict(bool, {pygame.K_SPACE: True})):
            self.player.update(self.platforms)
        self.assertFalse(self.player.en_reposo())
        self.assertLess(self.player.rect.bottom, 200)
        for _ in range(90):
            self.player.update(self.platforms)
        for _ in range(60):
            self.player.update(self.platforms)
            self.assertTrue(self.player.en_reposo())
            self.assertEqual(self.player.rect.bottom, 200)

    def test_leaving_edge_or_removing_support_starts_fall(self):
        for removing in (False, True):
            with self.subTest(removing=removing):
                player = Player(50 if removing else 160, 152, 800, 600)
                player.en_suelo = True
                platforms = pygame.sprite.Group() if removing else self.platforms
                player.update(platforms)
                self.assertFalse(player.en_reposo())
                self.assertFalse(player.en_suelo)
                for _ in range(4):
                    player.update(platforms)
                self.assertGreater(player.rect.bottom, 200)

    def test_small_air_gap_and_wall_do_not_count_as_ground(self):
        self.player.rect.bottom = 199
        self.player.rect = TruncatingRect(self.player.rect)
        self.player.update(self.platforms)
        self.assertFalse(self.player.en_suelo)
        self.assertFalse(self.player.en_reposo())
        wall = pygame.sprite.Group(Platform(self.player.rect.right, 100, 32, 200))
        self.player.update(wall)
        self.assertFalse(self.player.en_suelo)

    def test_crouch_and_standing_keep_feet_anchored(self):
        self.player.rect = TruncatingRect(self.player.rect)
        with patch('pygame.key.get_pressed', return_value=defaultdict(bool, {pygame.K_s: True})):
            self.player.update(self.platforms)
        self.assertFalse(self.player.en_reposo())
        self.assertEqual(self.player.rect.height, 24)
        self.player.update(self.platforms)
        self.assertEqual(self.player.rect.height, 48)
        self.assertEqual(self.player.rect.bottom, 200)
        self.assertTrue(self.player.en_reposo())


if __name__ == '__main__':
    unittest.main()
