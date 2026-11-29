"""Tiras horizontales de seis fotogramas, sin alterar los PNG originales."""
from pathlib import Path
import pygame

DIRECTORIO = Path(__file__).resolve().parents[1] / "assets" / "sprites"


class CicloSprites:
    def __init__(self, nombre, ticks_por_frame=10, original_derecha=True):
        self.frames = ()
        self.espejos = ()
        self.ticks = 0
        self.ticks_por_frame = ticks_por_frame
        self.original_derecha = original_derecha
        try:
            hoja = pygame.image.load(str(DIRECTORIO / nombre))
            if hoja.get_size() != (384, 64):
                return
            self.frames = tuple(hoja.subsurface((i * 64, 0, 64, 64)).copy()
                                for i in range(6))
            self.espejos = tuple(pygame.transform.flip(frame, True, False)
                                for frame in self.frames)
        except (OSError, pygame.error):
            # Sigue disponible la representación provisional si falta la hoja.
            pass

    def avanzar(self, activo):
        self.ticks = (self.ticks + 1) % (6 * self.ticks_por_frame) if activo else 0

    def imagen(self, derecha):
        if not self.frames:
            return None
        frames = self.frames if derecha == self.original_derecha else self.espejos
        return frames[self.ticks // self.ticks_por_frame]
