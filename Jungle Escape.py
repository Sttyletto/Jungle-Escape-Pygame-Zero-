# Escreva o seu código aqui :-)
import pgzrun #biblioteca do Pygame Zero
import random #biblioteca importante para randomizar números
import math #biblioteca importante para cálculos

class Player(Actor):
    def __init__(self):
        super().__init__("idle1")
        self.vx = 4
        self.vy = 0
        self.gravity = 0.6
        self.jump_count = 2
        self.jump_force = -11
        self.move = {"left": False, "right": False}
        self.facing_right = False
        self.grounded = True

        self.animations = {}
        actions = {
            "idle": 4,
            "run": 6,
            "jump": 4,
        }
        # Preenche o dicionário de animações
        for action, frames in actions.items():
            self.animations[f"{action}_right"] = [f"{action}{i}_right" for i in range(1, frames + 1)]
            self.animations[f"{action}_left"] = [f"{action}{i}_left" for i in range(1, frames + 1)]

        self.current_anim = [""]
        self.current_state = 0
        self.animation_frame = 0

        clock.schedule_interval(self.animate_player, 0.1)

    def animate_player(self):
        #Animation State Machine
        facing = "right" if self.facing_right else "left"
        action = "idle"
        if self.current_state == 0:
            action = "idle"
        elif self.current_state == 1:
            action = "run"
        elif self.current_state == 2:
            action = "jump"

        self.current_anim = self.animations[f"{action}_{facing}"]
        self.animation_frame = (self.animation_frame + 1) % len(self.current_anim)
        self.image = self.current_anim[self.animation_frame]

    def player_update(self, is_solid_func, death_func):
        # Checa altura para morte
        if self.y > 740:
            death_func()

        # Gravidade
        self.vy += self.gravity

        # Checando o movimento vertical a todo pixel para manter a colisão fluída
        for _ in range(int(abs(self.vy))):
            # Direção do movimento: 1 para baixo, -1 para cima
            step = 1 if self.vy > 0 else -1
            # Checa o ponto de colisão preciso
            precise_y = self.bottom if step > 0 else self.top
            if not is_solid_func(self.x, precise_y + step):
                self.y += step
                self.grounded = False
            else:
                self.vy = 0
                if step == 1:
                    self.grounded = True
                    self.jump_count = 2
                break

        # Movimento Horizontal
        if self.move["left"] and not is_solid_func(self.left - 1, self.y):
            self.x -= self.vx
            self.facing_right = False
        elif self.move["right"] and not is_solid_func(self.right + 1, self.y):
            self.x += self.vx
            self.facing_right = True

        #Animação
        if self.grounded:
            if self.move["right"] or self.move["left"]:
                self.current_state = 1
            else:
                self.current_state = 0
        else:
            self.current_state = 2


class Samurai(Actor):
    def __init__(self, distance, right, x, y):
        super().__init__("idle1")
        self.distance = distance
        self.timing = random.uniform(0.5, 2.0)
        self.vx = 170 # quanto maior mais lento
        self.original_x = x
        self.original_y = y
        self.facing_right = right

        self.animations = {}
        actions = {
            "idle": 10,
            "run": 16,
        }
        # Preenche o dicionário de animações
        for action, frames in actions.items():
            self.animations[f"{action}_right"] = [f"samurai_{action}_right{i}" for i in range(1, frames + 1)]
            self.animations[f"{action}_left"] = [f"samurai_{action}_left{i}" for i in range(1, frames + 1)]

        self.current_anim = [""]
        self.current_state = 0
        self.animation_frame = 0
        self.x = self.original_x
        self.y = self.original_y
        clock.schedule_interval(self.animate_samurai, 0.1)
        self.walk()

    def animate_samurai(self):
        #Animation State Machine
        facing = "right" if self.facing_right else "left"
        action = "idle"
        if self.current_state == 0:
            action = "idle"
        if self.current_state == 1:
            action = "run"

        self.current_anim = self.animations[f"{action}_{facing}"]
        self.animation_frame = (self.animation_frame + 1) % len(self.current_anim)
        self.image = self.current_anim[self.animation_frame]

    def walk(self):
        self.current_state = 1
        duration = self.distance / self.vx
        if self.facing_right:
            animate(self, pos=(self.x + self.distance, self.y), duration= duration, tween='linear', on_finished=self.idle)
        else:
            animate(self, pos=(self.x - self.distance, self.y), duration= duration, tween='linear', on_finished=self.idle)

    def idle(self):
        self.current_state = 0
        # Inverte o lado
        self.facing_right = not self.facing_right
        clock.schedule_unique(self.walk, self.timing)

    def samurai_update(self, check_player_func):
        # Confere colisão com o player
        check_player_func(self.x, self.y, 30)

    def samurai_draw(self):
        self.draw()


class Slime(Actor):
    def __init__(self, slime_type, x, y):
        super().__init__("idle1")
        self.slime_type = slime_type
        self.x = x
        self.y = y
        self.scale = 2
        self.animations = {}
        positions = {
            "groundright": 6,
            "ground": 6
        }
        # Preenche o dicionário de animações
        for position, frames in positions.items():
            self.animations[f"{position}"] = [f"slime_{position}{i}" for i in range(1, frames + 1)]

        self.current_anim = [""]
        self.current_state = 0
        self.animation_frame = 0
        clock.schedule_interval(self.animate_slime, 0.2)

    def animate_slime(self):
        #Animation State Machine
        self.current_anim = self.animations[f"{self.slime_type}"]
        self.animation_frame = (self.animation_frame + 1) % len(self.current_anim)
        self.image = self.current_anim[self.animation_frame]

    def slime_update(self, check_player_func):
        # Confere colisão com o player
        check_player_func(self.x, self.y + 20, 35) #O Slime precisa desse offset de 20 na detecção

    def slime_draw(self):
        self.draw()


# Constantes
WIDTH = 1280
HEIGHT = 720
PLAYER_X = 100
PLAYER_Y = 550
FINISH_X = -30
FINISH_Y = 115
TILE = 32
MASTER_VOLUME = 0.4

# Actors
bg = Actor("background")
p = Player()
p.x = PLAYER_X
p.y = PLAYER_Y

# Menu
bg_big = Actor("background_big")
bg_big.x = 720
bg_big.y = 0
menu_text = Actor("mainscreen")
start_button = Actor("startbutton_idle")
start_button.x = 640
start_button.y = 360
start_images = ["startbutton_idle", "startbutton_hover", "startbutton_press"]
toggle_sound_button = Actor("sound_on", pos=(50, 50))
exit_button = Actor("exit", pos=(1200, 50))
sound_active = True
win = Actor("win")
tela = 0


# Toca a música
music.play("time_for_adventure")

# Ajusta o volume de todos os sons
music.set_volume(MASTER_VOLUME)
# Volumes individuais devido ao volume de cada som
# Em um projeto maior isso seria mixado previamente
sounds.jump.set_volume(0.1)
sounds.coin.set_volume(0.4)
sounds.power_up.set_volume(0.1)
sounds.tap.set_volume(0.4)
sounds.hurt.set_volume(0.4)

# Cria todos os samurais, inimigo móvel, + 10 é para posicionar o sprite corretamente no chão
samurais = [
Samurai(200, True, TILE * 18, (TILE * 5) + 10),
Samurai(100, True, TILE * 31, (TILE * 12) + 10),
Samurai(250, False, TILE * 34, (TILE * 5) + 10),
Samurai(200, False, TILE * 22, (TILE * 16) + 10)
]
# Cria os Slimes, inimigo fixo
slimes = [
Slime("groundright", TILE * 13, TILE * 8),
Slime("ground", TILE * 25, TILE * 13)
]

def player_death():
    sounds.hurt.play()
    p.x = PLAYER_X
    p.y = PLAYER_Y
    p.vy = 0


# Confere a distância do inimigo com o jogador para mata-lo
def check_player(x, y, hit_box_size):
    distance = math.hypot(p.x - x, p.y - y)
    if distance < hit_box_size:
        player_death()


# Método para carregamento do arquivo CSV de tilemap
def load_map(file):
    matriz = []
    #abre o arquivo e transforma linhas e colunas em números
    with open(file, "r") as f:
        for line in f:
            p = line.strip().split(',')
            num = [int(n) for n in p if n != '']
            matriz.append(num)
    return matriz
tilemap = load_map('tilemap.csv')


# Mapa de imagens para o Tileset, atribui um número para cada tile
tiles = {}
solid = list(range(35))
for i in range(35):
    tiles[i] = "tile_" + str(i)

def is_solid(x, y):
    col = int(x // TILE)
    lin = int(y // TILE)
    if 0 <= lin < len(tilemap) and 0 <= col < len(tilemap[0]):
        return tilemap[lin][col] in solid
    return False


def on_key_down(key):
    if tela == 1:
        if key == keys.A or key == keys.LEFT:
            p.move["left"] = True
        if key == keys.D or key == keys.RIGHT:
            p.move["right"] = True
        if key == keys.W or key == keys.UP:
            if p.jump_count > 0:
                p.vy = p.jump_force
                p.animation_frame = 0
                p.jump_count -= 1
                sounds.jump.play()


def on_key_up(key):
    if tela == 1:
        if key == keys.A or key == keys.LEFT:
            p.move["left"] = False

        if key == keys.D or key == keys.RIGHT:
            p.move["right"] = False


def on_mouse_move(pos):
    if start_button.collidepoint(pos):
        start_button.image = start_images[1]
    else:
        start_button.image = start_images[0]

pressing_start = False

def on_mouse_down(pos, button):
    global sound_active, pressing_start
    if button == mouse.LEFT:
        if start_button.collidepoint(pos) and tela == 0:
            sounds.tap.play()
            pressing_start = True
            start_button.image = start_images[2]
        if toggle_sound_button.collidepoint(pos):
            sound_active = not sound_active
            if sound_active:
                toggle_sound(True)
                toggle_sound_button.image = "sound_on"
            else:
                toggle_sound(False)
                toggle_sound_button.image = "sound_off"
        if exit_button.collidepoint(pos):
            exit()


def on_mouse_up(pos, button):
    global pressing_start
    if button == mouse.LEFT:
        if start_button.collidepoint(pos) and tela == 0 and pressing_start:
            start_game()
            start_button.image = start_images[0]
        pressing_start = False


def toggle_sound(on_off):

    vol = MASTER_VOLUME if on_off else 0

    music.set_volume(vol)
    # Atualiza o volume de cada efeito sonoro individualmente
    sounds.jump.set_volume(0.1 if on_off else 0)
    sounds.coin.set_volume(0.4 if on_off else 0)
    sounds.hurt.set_volume(0.4 if on_off else 0)
    sounds.tap.set_volume(0.4 if on_off else 0)


def start_game():
    global tela
    p.x = PLAYER_X
    p.y = PLAYER_Y
    p.vy = 0
    tela = 1
    music.stop()
    music.play("scene_music")


def update():
    if tela == 0:
        bg_big.x = bg_big.x - 0.4 if bg_big.x > 0 else 720

    elif tela == 1:
        p.player_update(is_solid, player_death)
        for samurai in samurais:
            samurai.samurai_update(check_player)
        for slime in slimes:
            slime.slime_update(check_player)

        # Confere se o jogador chegou no final
        distance = math.hypot(p.x - FINISH_X, p.y - FINISH_Y)
        if distance < 70:
            # Venceu
            sounds.coin.play()
            player_win()


def player_win():
    global tela
    tela = 2
    music.stop()
    music.play("win")
    clock.schedule_unique(restart_game, 5)
    p.move["left"] = False
    p.move["right"] = False



def restart_game():
    global tela
    tela = 0
    music.stop()
    music.play("time_for_adventure")


def draw():
    # Switch case para cada tela do jogo
    if tela == 0:
        bg_big.draw()
        menu_text.draw()
        start_button.draw()
        exit_button.draw()
        toggle_sound_button.draw()
        # Menu Inicial
    elif tela == 1:
        bg.draw()
        for samurai in samurais:
            samurai.samurai_draw()
        for slime in slimes:
            slime.slime_draw()
        # Transforma a matriz em números identificáveis no dicionário de tiles
        for h_index, l in enumerate(tilemap):
            for v_index, tile_id in enumerate(l):

                # Calcula a posição
                x_pos = v_index * TILE
                y_pos = h_index * TILE

                # Desenha o Mapa
                if tile_id in tiles:
                    i = tiles[tile_id]
                    screen.blit(i, (x_pos, y_pos))
        p.draw()
        exit_button.draw()
        toggle_sound_button.draw()

    elif tela == 2:

        win.draw()
        exit_button.draw()
        toggle_sound_button.draw()


