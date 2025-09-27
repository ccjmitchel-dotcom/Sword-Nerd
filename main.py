import pygame
import sys
import random
import math

# Inicializar Pygame
pygame.init()

# Constantes
ANCHO = 1024
ALTO = 768
FPS = 60
NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)
ROJO = (255, 0, 0)
VERDE = (0, 255, 0)
AZUL = (0, 0, 255)
AMARILLO = (255, 255, 0)
GRIS = (128, 128, 128)
MARRON = (139, 69, 19)

class Jugador:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.ancho = 32
        self.alto = 32
        self.velocidad = 5
        self.vida_maxima = 100
        self.vida = self.vida_maxima
        self.atacando = False
        self.tiempo_ataque = 0
        self.rango_ataque = 50
        
    def mover(self, dx, dy, paredes):
        nuevo_x = self.x + dx * self.velocidad
        nuevo_y = self.y + dy * self.velocidad
        
        # Verificar colisiones con paredes
        jugador_rect = pygame.Rect(nuevo_x, nuevo_y, self.ancho, self.alto)
        colision = False
        
        for pared in paredes:
            if jugador_rect.colliderect(pared):
                colision = True
                break
                
        if not colision:
            self.x = nuevo_x
            self.y = nuevo_y
            
        # Mantener dentro de la pantalla
        self.x = max(0, min(self.x, ANCHO - self.ancho))
        self.y = max(0, min(self.y, ALTO - self.alto))
    
    def atacar(self):
        self.atacando = True
        self.tiempo_ataque = 20
    
    def actualizar(self):
        if self.tiempo_ataque > 0:
            self.tiempo_ataque -= 1
        else:
            self.atacando = False
    
    def recibir_dano(self, dano):
        self.vida -= dano
        if self.vida < 0:
            self.vida = 0
    
    def dibujar(self, pantalla):
        color = VERDE if not self.atacando else AMARILLO
        pygame.draw.rect(pantalla, color, (self.x, self.y, self.ancho, self.alto))
        
        # Dibujar rango de ataque si está atacando
        if self.atacando:
            pygame.draw.circle(pantalla, AMARILLO, 
                             (int(self.x + self.ancho//2), int(self.y + self.alto//2)), 
                             self.rango_ataque, 2)

class Enemigo:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.ancho = 24
        self.alto = 24
        self.velocidad = 2
        self.vida = 50
        self.dano = 10
        self.tiempo_ataque = 0
        self.vivo = True
        
    def perseguir_jugador(self, jugador, paredes):
        if not self.vivo:
            return
            
        dx = jugador.x - self.x
        dy = jugador.y - self.y
        distancia = math.sqrt(dx*dx + dy*dy)
        
        if distancia > 0:
            dx /= distancia
            dy /= distancia
            
            nuevo_x = self.x + dx * self.velocidad
            nuevo_y = self.y + dy * self.velocidad
            
            # Verificar colisiones con paredes
            enemigo_rect = pygame.Rect(nuevo_x, nuevo_y, self.ancho, self.alto)
            colision = False
            
            for pared in paredes:
                if enemigo_rect.colliderect(pared):
                    colision = True
                    break
                    
            if not colision:
                self.x = nuevo_x
                self.y = nuevo_y
    
    def atacar_jugador(self, jugador):
        if not self.vivo or self.tiempo_ataque > 0:
            return
            
        dx = jugador.x - self.x
        dy = jugador.y - self.y
        distancia = math.sqrt(dx*dx + dy*dy)
        
        if distancia < 40:  # Rango de ataque del enemigo
            jugador.recibir_dano(self.dano)
            self.tiempo_ataque = 60  # Cooldown de ataque
    
    def recibir_dano(self, dano):
        self.vida -= dano
        if self.vida <= 0:
            self.vivo = False
    
    def actualizar(self):
        if self.tiempo_ataque > 0:
            self.tiempo_ataque -= 1
    
    def dibujar(self, pantalla):
        if self.vivo:
            pygame.draw.rect(pantalla, ROJO, (self.x, self.y, self.ancho, self.alto))

class Objeto:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.ancho = 20
        self.alto = 20
        self.recogido = False
        
    def verificar_colision(self, jugador):
        if self.recogido:
            return False
            
        jugador_rect = pygame.Rect(jugador.x, jugador.y, jugador.ancho, jugador.alto)
        objeto_rect = pygame.Rect(self.x, self.y, self.ancho, self.alto)
        
        if jugador_rect.colliderect(objeto_rect):
            self.recogido = True
            return True
        return False
    
    def dibujar(self, pantalla):
        if not self.recogido:
            pygame.draw.rect(pantalla, AZUL, (self.x, self.y, self.ancho, self.alto))

class Nivel:
    def __init__(self, numero):
        self.numero = numero
        self.paredes = []
        self.enemigos = []
        self.objetos = []
        self.objetos_necesarios = 3 + numero  # Más objetos en niveles superiores
        self.completado = False
        self.generar_nivel()
    
    def generar_nivel(self):
        # Generar paredes del laberinto
        self.generar_laberinto()
        
        # Generar enemigos
        for _ in range(2 + self.numero):
            while True:
                x = random.randint(100, ANCHO - 100)
                y = random.randint(100, ALTO - 100)
                enemigo_rect = pygame.Rect(x, y, 24, 24)
                
                colision = False
                for pared in self.paredes:
                    if enemigo_rect.colliderect(pared):
                        colision = True
                        break
                
                if not colision:
                    self.enemigos.append(Enemigo(x, y))
                    break
        
        # Generar objetos
        for _ in range(self.objetos_necesarios):
            while True:
                x = random.randint(50, ANCHO - 50)
                y = random.randint(50, ALTO - 50)
                objeto_rect = pygame.Rect(x, y, 20, 20)
                
                colision = False
                for pared in self.paredes:
                    if objeto_rect.colliderect(pared):
                        colision = True
                        break
                
                if not colision:
                    self.objetos.append(Objeto(x, y))
                    break
    
    def generar_laberinto(self):
        # Bordes de la pantalla
        self.paredes.append(pygame.Rect(0, 0, ANCHO, 20))  # Arriba
        self.paredes.append(pygame.Rect(0, ALTO-20, ANCHO, 20))  # Abajo
        self.paredes.append(pygame.Rect(0, 0, 20, ALTO))  # Izquierda
        self.paredes.append(pygame.Rect(ANCHO-20, 0, 20, ALTO))  # Derecha
        
        # Paredes internas aleatorias
        for _ in range(10 + self.numero * 2):
            ancho_pared = random.randint(60, 150)
            alto_pared = random.randint(20, 40)
            x = random.randint(50, ANCHO - ancho_pared - 50)
            y = random.randint(50, ALTO - alto_pared - 50)
            self.paredes.append(pygame.Rect(x, y, ancho_pared, alto_pared))
    
    def actualizar(self, jugador):
        # Actualizar enemigos
        for enemigo in self.enemigos:
            enemigo.actualizar()
            enemigo.perseguir_jugador(jugador, self.paredes)
            enemigo.atacar_jugador(jugador)
        
        # Verificar ataques del jugador
        if jugador.atacando:
            jugador_centro = (jugador.x + jugador.ancho//2, jugador.y + jugador.alto//2)
            for enemigo in self.enemigos:
                if enemigo.vivo:
                    enemigo_centro = (enemigo.x + enemigo.ancho//2, enemigo.y + enemigo.alto//2)
                    distancia = math.sqrt((jugador_centro[0] - enemigo_centro[0])**2 + 
                                        (jugador_centro[1] - enemigo_centro[1])**2)
                    if distancia <= jugador.rango_ataque:
                        enemigo.recibir_dano(25)
        
        # Verificar recolección de objetos
        for objeto in self.objetos:
            objeto.verificar_colision(jugador)
        
        # Verificar si el nivel está completado
        objetos_recogidos = sum(1 for obj in self.objetos if obj.recogido)
        if objetos_recogidos >= self.objetos_necesarios:
            self.completado = True
    
    def dibujar(self, pantalla):
        # Dibujar paredes
        for pared in self.paredes:
            pygame.draw.rect(pantalla, MARRON, pared)
        
        # Dibujar enemigos
        for enemigo in self.enemigos:
            enemigo.dibujar(pantalla)
        
        # Dibujar objetos
        for objeto in self.objetos:
            objeto.dibujar(pantalla)

class Juego:
    def __init__(self):
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("Swordigo - Aventura 2D")
        self.reloj = pygame.time.Clock()
        self.jugador = Jugador(50, 50)
        self.nivel_actual = 1
        self.nivel = Nivel(self.nivel_actual)
        self.fuente = pygame.font.Font(None, 36)
        self.juego_terminado = False
        
    def manejar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:
                    self.jugador.atacar()
                elif evento.key == pygame.K_r and self.juego_terminado:
                    self.reiniciar_juego()
        return True
    
    def actualizar(self):
        if self.juego_terminado:
            return
            
        # Movimiento del jugador
        teclas = pygame.key.get_pressed()
        dx = dy = 0
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            dx = -1
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            dx = 1
        if teclas[pygame.K_UP] or teclas[pygame.K_w]:
            dy = -1
        if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
            dy = 1
            
        self.jugador.mover(dx, dy, self.nivel.paredes)
        self.jugador.actualizar()
        
        # Actualizar nivel
        self.nivel.actualizar(self.jugador)
        
        # Verificar si el jugador murió
        if self.jugador.vida <= 0:
            self.juego_terminado = True
        
        # Verificar si el nivel está completado
        if self.nivel.completado:
            self.siguiente_nivel()
    
    def siguiente_nivel(self):
        self.nivel_actual += 1
        self.nivel = Nivel(self.nivel_actual)
        self.jugador.x = 50
        self.jugador.y = 50
        self.jugador.vida = self.jugador.vida_maxima  # Restaurar vida
    
    def reiniciar_juego(self):
        self.jugador = Jugador(50, 50)
        self.nivel_actual = 1
        self.nivel = Nivel(self.nivel_actual)
        self.juego_terminado = False
    
    def dibujar(self):
        self.pantalla.fill(NEGRO)
        
        if not self.juego_terminado:
            # Dibujar nivel
            self.nivel.dibujar(self.pantalla)
            
            # Dibujar jugador
            self.jugador.dibujar(self.pantalla)
            
            # Dibujar UI
            self.dibujar_ui()
        else:
            # Pantalla de game over
            texto = self.fuente.render("¡GAME OVER!", True, ROJO)
            rect = texto.get_rect(center=(ANCHO//2, ALTO//2))
            self.pantalla.blit(texto, rect)
            
            texto2 = self.fuente.render("Presiona R para reiniciar", True, BLANCO)
            rect2 = texto2.get_rect(center=(ANCHO//2, ALTO//2 + 50))
            self.pantalla.blit(texto2, rect2)
        
        pygame.display.flip()
    
    def dibujar_ui(self):
        # Barra de vida
        barra_ancho = 200
        barra_alto = 20
        vida_porcentaje = self.jugador.vida / self.jugador.vida_maxima
        
        pygame.draw.rect(self.pantalla, ROJO, (10, 10, barra_ancho, barra_alto))
        pygame.draw.rect(self.pantalla, VERDE, (10, 10, barra_ancho * vida_porcentaje, barra_alto))
        pygame.draw.rect(self.pantalla, BLANCO, (10, 10, barra_ancho, barra_alto), 2)
        
        # Texto de vida
        texto_vida = self.fuente.render(f"Vida: {int(self.jugador.vida)}/{self.jugador.vida_maxima}", True, BLANCO)
        self.pantalla.blit(texto_vida, (10, 35))
        
        # Nivel actual
        texto_nivel = self.fuente.render(f"Nivel: {self.nivel_actual}", True, BLANCO)
        self.pantalla.blit(texto_nivel, (10, 70))
        
        # Objetos recogidos
        objetos_recogidos = sum(1 for obj in self.nivel.objetos if obj.recogido)
        texto_objetos = self.fuente.render(f"Objetos: {objetos_recogidos}/{self.nivel.objetos_necesarios}", True, BLANCO)
        self.pantalla.blit(texto_objetos, (10, 105))
        
        # Controles
        texto_controles = pygame.font.Font(None, 24).render("WASD/Flechas: Mover | Espacio: Atacar", True, BLANCO)
        self.pantalla.blit(texto_controles, (10, ALTO - 30))
    
    def ejecutar(self):
        ejecutando = True
        while ejecutando:
            ejecutando = self.manejar_eventos()
            self.actualizar()
            self.dibujar()
            self.reloj.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    juego = Juego()
    juego.ejecutar()