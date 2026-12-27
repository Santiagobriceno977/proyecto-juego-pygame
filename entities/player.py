import pygame
from config import ANCHO_MUNDO
from entities.sprite_animation import CicloSprites



class Player(pygame.sprite.Sprite):

  def __init__(self, x, y, ancho_pantalla, alto_pantalla):
    super().__init__()

    # === SISTEMA DE INVENTARIO DE ARMAS (Ranuras fijas: 0=Pistola, 1=Escopeta, 2=Metralleta) ===
    self.inventario = [None, None, None]
    self.indice_arma_activa = 0  # Índice de qué arma estamos usando
    self.arma_equipada = None  # Referencia rápida al arma actual

    # === ATRIBUTOS DE VIDA Y BLINDAJE ===
    self.vida_maxima = 100
    self.vida = 100
    self.blindaje_maximo = 50
    self.blindaje = 50
    self.tiempo_invulnerabilidad = 750  # Milisegundos entre impactos recibidos
    self.ultimo_daño = -self.tiempo_invulnerabilidad

    # Dimensiones estándar del jugador
    self.ancho = 32
    self.alto_normal = 48
    self.alto_agachado = 24

    # Superficies pre-creadas
    self.imagen_normal = pygame.Surface((self.ancho, self.alto_normal))
    self.imagen_normal.fill((0, 255, 0))

    self.imagen_agachado = pygame.Surface((self.ancho, self.alto_agachado))
    self.imagen_agachado.fill((0, 180, 0))

    self.image = self.imagen_normal
    self.rect = self.image.get_rect()
    self.rect.x = x
    self.rect.y = y

    self.ancho_mundo = ANCHO_MUNDO
    self.ancho_pantalla = ancho_pantalla
    self.alto_pantalla = alto_pantalla

    # Variables de movimiento y físicas
    self.velocidad_x = 5
    self.vel_y = 0
    self.gravedad = 0.5
    self.fuerza_salto = -11
    self.en_suelo = False
    self.agachado = False

    # === ATRIBUTOS PARA EL SISTEMA DE ARMAS ===
    self.mirando_derecha = True  # Dirección inicial del jugador
    self.movimiento_x = 0
    self.duracion_indicador_arma = 1200  # ms que permanece visible el recuadro de arma
    self.mostrar_arma_hasta = 0
    self.animacion_idle = CicloSprites("jugador_idle.png", ticks_por_frame=10)

  def mostrar_indicador_arma(self):
    """Reinicia el temporizador del recuadro flotante de arma (1,2 s)."""
    if self.arma_equipada is not None:
      self.mostrar_arma_hasta = pygame.time.get_ticks() + self.duracion_indicador_arma

  def recibir_daño(self, cantidad):
    """Absorbe el golpe con blindaje y devuelve si se aceptó el impacto."""
    tiempo = pygame.time.get_ticks()
    if (cantidad <= 0 or self.vida <= 0
        or tiempo - self.ultimo_daño < self.tiempo_invulnerabilidad):
      return False

    daño_absorbido = min(self.blindaje, cantidad)
    self.blindaje -= daño_absorbido
    self.vida = max(0, self.vida - (cantidad - daño_absorbido))
    self.ultimo_daño = tiempo
    return True

  def update(self, plataformas):
    teclas = pygame.key.get_pressed()
    movimiento_x = 0

    # Determinar si se desea agachar
    tecla_abajo = teclas[pygame.K_DOWN] or teclas[pygame.K_s]

    if tecla_abajo and self.en_suelo:
      if not self.agachado:
        pie_izquierdo = self.rect.left
        pie_inferior = self.rect.bottom
        self.image = self.imagen_agachado
        self.rect = self.image.get_rect()
        self.rect.left = pie_izquierdo
        self.rect.bottom = pie_inferior
        self.agachado = True
    else:
      if self.agachado and not tecla_abajo:
        pie_izquierdo = self.rect.left
        pie_inferior = self.rect.bottom
        self.image = self.imagen_normal
        self.rect = self.image.get_rect()
        self.rect.left = pie_izquierdo
        self.rect.bottom = pie_inferior
        self.agachado = False

    velocidad_actual = self.velocidad_x / 2 if self.agachado else self.velocidad_x

    # Movimiento horizontal y actualización de la dirección en la que mira
    if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
      movimiento_x = -velocidad_actual
      self.mirando_derecha = False  # Está mirando a la izquierda
    if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
      movimiento_x = velocidad_actual
      self.mirando_derecha = True  # Está mirando a la derecha

    self.movimiento_x = movimiento_x
    self.rect.x += movimiento_x
    self.gestionar_colisiones_x(plataformas)

    if (
        (teclas[pygame.K_SPACE] or teclas[pygame.K_UP])
        and self.en_suelo
        and not self.agachado
    ):
      self.vel_y = self.fuerza_salto
      self.en_suelo = False

    self.vel_y += self.gravedad
    self.rect.y += self.vel_y
    self.en_suelo = False

    self.gestionar_colisiones_y(plataformas)

    # Estar apoyado no requiere penetrar el suelo en cada fotograma.
    # Rect usa píxeles enteros: una caída fraccionaria puede redondearse a cero.
    if self.vel_y >= 0 and any(
        self.rect.bottom == plataforma.rect.top
        and self.rect.left < plataforma.rect.right
        and self.rect.right > plataforma.rect.left
        for plataforma in plataformas
    ):
      self.en_suelo = True
      self.vel_y = 0

    if self.rect.left < 0:
      self.rect.left = 0
    elif self.rect.right > self.ancho_mundo:
      self.rect.right = self.ancho_mundo

    if self.rect.top > self.alto_pantalla:
      self.rect.x = 100
      self.rect.y = 100
      self.vel_y = 0

    self.animacion_idle.avanzar(self.en_reposo())

  def en_reposo(self):
    return (self.vida > 0 and self.en_suelo and not self.agachado
            and self.movimiento_x == 0 and self.vel_y == 0)

  def dibujar(self, superficie, camara_x=0, camara_y=0):
    imagen = self.animacion_idle.imagen(self.mirando_derecha) if self.en_reposo() else None
    if imagen is None:
      imagen = self.image
    destino = imagen.get_rect(midbottom=(self.rect.centerx - camara_x,
                                        self.rect.bottom - camara_y))
    superficie.blit(imagen, destino)

  def gestionar_colisiones_x(self, plataformas):
    for plataforma in pygame.sprite.spritecollide(
        self, plataformas, False
    ):
      if self.rect.centerx < plataforma.rect.centerx:
        self.rect.right = plataforma.rect.left
      else:
        self.rect.left = plataforma.rect.right

  def gestionar_colisiones_y(self, plataformas):
    for plataforma in pygame.sprite.spritecollide(
        self, plataformas, False
    ):
      if self.vel_y > 0:
        self.rect.bottom = plataforma.rect.top
        self.vel_y = 0
        self.en_suelo = True
      elif self.vel_y < 0:
        self.rect.top = plataforma.rect.bottom
        self.vel_y = 0


