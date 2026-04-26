import pygame
import random
import sys
import os

pygame.init()

# ====================== НАСТРОЙКИ ======================
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIME = (0, 255, 0)
RED = (255, 0, 0)
OLIVE = (128, 128, 0)
SILVER = (192, 192, 192)

# Размеры окон
SCREEN_SIZES = {
    "Small": (600, 480),
    "Medium": (800, 640),
    "Large": (1000, 800),
    "HD": (2560, 1440),
}

WIDTH, HEIGHT = SCREEN_SIZES["Medium"]
SNAKE_SIZE = 20

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Змейка")

clock = pygame.time.Clock()

font_big = pygame.font.SysFont('times new roman', 60)
font_medium = pygame.font.SysFont('consolas', 30)
font_small = pygame.font.SysFont('consolas', 20)

# ====================== ЗВУКИ ======================
pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

def load_sound(filename):
    path = os.path.join("sounds", filename)
    if os.path.exists(path):
        return pygame.mixer.Sound(path)
    else:
        print(f"Звук не найден: {path}")
        return None

# Звуковые эффекты
eat_sound = load_sound("eat.wav")
bonus_sound = load_sound("bonus.wav")
death_sound = load_sound("death.wav")

# Фоновая музыка
background_music_path = os.path.join("sounds", "background.wav")   # ← поменяй имя файла, если нужно

if os.path.exists(background_music_path):
    try:
        pygame.mixer.music.load(background_music_path)
        print("✅ Фоновая музыка загружена успешно")
    except Exception as e:
        print(f"Ошибка загрузки музыки: {e}")
        background_music_path = None
else:
    print(f"Файл background.ogg не найден в папке 'sounds'")
    background_music_path = None

# ====================== МЕНЮ ======================
def draw_menu(selected_mode, selected_size):
    screen.fill(BLACK)
    
    title = font_big.render("ЗМЕЙКА", True, LIME)
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 80))
    
    mode_text = font_medium.render("Выберите режим:", True, WHITE)
    screen.blit(mode_text, (WIDTH//2 - mode_text.get_width()//2, 200))
    
    classic_color = OLIVE if selected_mode == 0 else WHITE
    hard_color = OLIVE if selected_mode == 1 else WHITE
    
    classic = font_medium.render("1. CLASSIC", True, classic_color)
    hard = font_medium.render("2. HARD (препятствия + бонус)", True, hard_color)
    
    screen.blit(classic, (WIDTH//2 - classic.get_width()//2, 260))
    screen.blit(hard, (WIDTH//2 - hard.get_width()//2, 310))
    
    size_text = font_medium.render("Размер экрана:", True, WHITE)
    screen.blit(size_text, (WIDTH//2 - size_text.get_width()//2, 380))
    
    sizes = list(SCREEN_SIZES.keys())
    for i, size_name in enumerate(sizes):
        color = OLIVE if selected_size == i else WHITE
        text = font_medium.render(f"{i+1}. {size_name}", True, color)
        screen.blit(text, (WIDTH//2 - text.get_width()//2, 430 + i * 50))
    
    instruction = font_small.render("↑ ↓ — режим    1 2 3 4 — размер    ENTER — играть", True, WHITE)
    screen.blit(instruction, (WIDTH//2 - instruction.get_width()//2, HEIGHT - 80))
    
    pygame.display.flip()

# ====================== ИГРОВОЙ ЦИКЛ ======================
def game_loop(mode, width, height):
    global WIDTH, HEIGHT, screen
    WIDTH, HEIGHT = width, height
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(f"Змейка — {mode} Mode")
    
    # Начальная змейка
    snake_body = [[WIDTH//2, HEIGHT//2]]
    for i in range(1, 4):
        snake_body.append([WIDTH//2 - i * SNAKE_SIZE, HEIGHT//2])
    
    direction = 'RIGHT'
    change_to = direction
    score = 0
    speed = 10
    
    # Препятствия только в HARD режиме
    obstacles = []
    if mode == "HARD":
        for _ in range(15):
            while True:
                obs = [random.randrange(2, (WIDTH//SNAKE_SIZE)-2) * SNAKE_SIZE,
                       random.randrange(2, (HEIGHT//SNAKE_SIZE)-2) * SNAKE_SIZE]
                if obs not in snake_body:
                    obstacles.append(obs)
                    break
    
    def generate_food(is_bonus=False):
        while True:
            food = [random.randrange(0, WIDTH//SNAKE_SIZE)*SNAKE_SIZE,
                    random.randrange(0, HEIGHT//SNAKE_SIZE)*SNAKE_SIZE]
            if food not in snake_body and food not in obstacles:
                return food, is_bonus
    
    food_pos, is_bonus = generate_food(False)
    bonus_timer = 0
    bonus_active = False
    
    # Запуск фоновой музыки (зацикливается автоматически)
    if background_music_path:
        pygame.mixer.music.play(-1)      # -1 = бесконечный цикл
        pygame.mixer.music.set_volume(0.35)   # громкость музыки
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and direction != 'DOWN':
                    change_to = 'UP'
                elif event.key == pygame.K_DOWN and direction != 'UP':
                    change_to = 'DOWN'
                elif event.key == pygame.K_LEFT and direction != 'RIGHT':
                    change_to = 'LEFT'
                elif event.key == pygame.K_RIGHT and direction != 'LEFT':
                    change_to = 'RIGHT'
        
        direction = change_to
        
        # Движение
        head = snake_body[0][:]
        if direction == 'UP':    head[1] -= SNAKE_SIZE
        elif direction == 'DOWN': head[1] += SNAKE_SIZE
        elif direction == 'LEFT': head[0] -= SNAKE_SIZE
        elif direction == 'RIGHT':head[0] += SNAKE_SIZE
        
        snake_body.insert(0, head)
        
        # Съедание еды
        ate = (head == food_pos)
        if ate:
            score += 20 if is_bonus else 10
            
            if is_bonus and bonus_sound:
                bonus_sound.play()
                speed = min(20, speed + 3)
                bonus_active = True
                bonus_timer = 90
            elif eat_sound:
                eat_sound.play()
            
            # Новая еда
            if mode == "HARD" and random.random() < 0.28:
                food_pos, is_bonus = generate_food(True)
            else:
                food_pos, is_bonus = generate_food(False)
        else:
            snake_body.pop()
        
        # Таймер бонуса
        if bonus_active:
            bonus_timer -= 1
            if bonus_timer <= 0:
                bonus_active = False
                speed = max(8, speed - 3)
        
        # Столкновения
        collision = False
        if (head[0] < 0 or head[0] >= WIDTH or head[1] < 0 or head[1] >= HEIGHT):
            collision = True
        for segment in snake_body[1:]:
            if head == segment:
                collision = True
        if mode == "HARD":
            for obs in obstacles:
                if head == obs:
                    collision = True
        
        if collision:
            if death_sound:
                death_sound.play()
            running = False
        
        # Отрисовка
        screen.fill(BLACK)
        
        for obs in obstacles:
            pygame.draw.rect(screen, SILVER, (*obs, SNAKE_SIZE, SNAKE_SIZE))
        
        for i, segment in enumerate(snake_body):
            color = OLIVE if i == 0 else LIME
            pygame.draw.rect(screen, color, (*segment, SNAKE_SIZE, SNAKE_SIZE))
        
        food_color = OLIVE if is_bonus else WHITE
        pygame.draw.rect(screen, food_color, (*food_pos, SNAKE_SIZE, SNAKE_SIZE))
        
        score_text = font_small.render(f'Score: {score}', True, WHITE)
        screen.blit(score_text, (15, 10))
        
        if mode == "HARD":
            hard_text = font_small.render("HARD MODE", True, RED)
            screen.blit(hard_text, (WIDTH - hard_text.get_width() - 15, 10))
        
        pygame.display.flip()
        clock.tick(speed)
    
    # Остановка музыки перед экраном смерти
    if background_music_path:
        pygame.mixer.music.stop()
    
    # Game Over экран
    screen.fill(BLACK)
    go_text = font_big.render('YOU DIED', True, RED)
    screen.blit(go_text, (WIDTH//2 - go_text.get_width()//2, HEIGHT//4))
    final = font_medium.render(f'Final Score: {score}', True, WHITE)
    screen.blit(final, (WIDTH//2 - final.get_width()//2, HEIGHT//2))
    pygame.display.flip()
    pygame.time.wait(3500)

# ====================== ЗАПУСК ======================
def main():
    selected_mode = 0
    selected_size = 1   # Medium по умолчанию
    
    while True:
        draw_menu(selected_mode, selected_size)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP or event.key == pygame.K_DOWN:
                    selected_mode = 1 if selected_mode == 0 else 0
                
                elif event.key == pygame.K_1 or event.key == pygame.K_KP1:
                    selected_mode = 0
                elif event.key == pygame.K_2 or event.key == pygame.K_KP2:
                    selected_mode = 1
                
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4,
                                 pygame.K_KP1, pygame.K_KP2, pygame.K_KP3, pygame.K_KP4):
                    idx = int(pygame.key.name(event.key)[-1]) - 1
                    if 0 <= idx < len(SCREEN_SIZES):
                        selected_size = idx
                
                elif event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
                    size_name = list(SCREEN_SIZES.keys())[selected_size]
                    w, h = SCREEN_SIZES[size_name]
                    game_loop("CLASSIC" if selected_mode == 0 else "HARD", w, h)
                    
                    # Возврат в меню
                    WIDTH, HEIGHT = SCREEN_SIZES["Medium"]
                    screen = pygame.display.set_mode((WIDTH, HEIGHT))

if __name__ == "__main__":
    main()
