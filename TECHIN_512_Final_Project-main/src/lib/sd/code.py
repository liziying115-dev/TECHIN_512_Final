import time
import board
import busio
import displayio
import digitalio
from adafruit_displayio_ssd1306 import SSD1306
from adafruit_display_text import label
import terminalio
import adafruit_adxl34x
from i2cdisplaybus import I2CDisplayBus
import random
import neopixel

# Hardware Configuration
NUM_PIXELS = 10
LED_PIN = board.D9
pixels = neopixel.NeoPixel(LED_PIN, NUM_PIXELS, brightness=0.3, auto_write=False)

# LED functions
def led_all_green():
    pixels.fill((0, 255, 0))
    pixels.show()

def led_all_red():
    pixels.fill((255, 0, 0))
    pixels.show()

def led_off():
    pixels.fill((0, 0, 0))
    pixels.show()

# Cleanup and initialize
displayio.release_displays()
i2c = busio.I2C(scl=board.D5, sda=board.D4)
while not i2c.try_lock():
    pass
i2c.unlock()

# OLED setup
WIDTH, HEIGHT = 128, 64
oled = SSD1306(I2CDisplayBus(i2c, device_address=0x3C), width=WIDTH, height=HEIGHT)

# ADXL345 setup
try:
    accel = adafruit_adxl34x.ADXL345(i2c)
    accel.range = adafruit_adxl34x.Range.RANGE_2_G
except:
    accel = None

def read_accel():
    if accel:
        try:
            return accel.acceleration
        except:
            pass
    return 0, 0, 0

# Button and Buzzer
btn = digitalio.DigitalInOut(board.D6)
btn.direction = digitalio.Direction.INPUT
btn.pull = digitalio.Pull.UP

buzzer = digitalio.DigitalInOut(board.D7)
buzzer.direction = digitalio.Direction.OUTPUT

def beep(duration=0.2):
    buzzer.value = True
    time.sleep(duration)
    buzzer.value = False

def buzzer_success():
    beep(0.4)

def buzzer_fail():
    beep(0.1)
    time.sleep(0.1)
    beep(0.1)

# High Score System
class HighScores:
    def __init__(self):
        self.scores = {"Easy": [], "Medium": [], "Hard": []}
    
    def add(self, difficulty, total_time):
        self.scores[difficulty].append(total_time)
        self.scores[difficulty].sort()
        self.scores[difficulty] = self.scores[difficulty][:3]
    
    def get(self, difficulty):
        return self.scores.get(difficulty, [])
    
    @staticmethod
    def format_time(seconds):
        return f"{int(seconds//60):02d}:{int(seconds%60):02d}"

high_scores = HighScores()

# Rotary Encoder
class Encoder:
    def __init__(self, pin_a, pin_b):
        self._a = digitalio.DigitalInOut(pin_a)
        self._a.switch_to_input(pull=digitalio.Pull.UP)
        self._b = digitalio.DigitalInOut(pin_b)
        self._b.switch_to_input(pull=digitalio.Pull.UP)
        self._last = (self._a.value, self._b.value)
        self._pos = 0
    
    def update(self):
        curr = (self._a.value, self._b.value)
        if curr != self._last:
            if self._last == (True, True):
                if curr == (False, True):
                    self._pos += 1
                    self._last = curr
                    return 1
                elif curr == (True, False):
                    self._pos -= 1
                    self._last = curr
                    return -1
            self._last = curr
        return 0
    
    def cleanup(self):
        self._a.deinit()
        self._b.deinit()

def hsv_to_rgb(h, s, v):
    if s == 0.0:
        return (int(v*255),)*3
    i = int(h*6.0)
    f = (h*6.0) - i
    p, q, t = v*(1-s), v*(1-s*f), v*(1-s*(1-f))
    i %= 6
    colors = [(v,t,p), (q,v,p), (p,v,t), (p,q,v), (t,p,v), (v,p,q)]
    return tuple(int(c*255) for c in colors[i])

# Opening Animation
def opening_animation():
    text_phases = [
        ("PIXEL", (WIDTH // 2, HEIGHT // 2 - 5)),
        ("PIXEL", (WIDTH // 2, HEIGHT // 2 - 3)),
        ("PIXEL CAT", (WIDTH // 2, HEIGHT // 2)),
        ("PIXEL CAT", (WIDTH // 2, HEIGHT // 2)),
    ]
    
    for i, (text, pos) in enumerate(text_phases):
        anim_group = displayio.Group()
        oled.root_group = anim_group
        title_label = label.Label(terminalio.FONT, text=text, color=0xFFFFFF)
        title_label.anchor_point = (0.5, 0.5)
        title_label.anchored_position = pos
        anim_group.append(title_label)
        oled.refresh()
        hue = int((i / len(text_phases)) * 255)
        color = hsv_to_rgb(hue / 255.0, 1.0, 0.5)
        pixels.fill(color)
        pixels.show()
        time.sleep(0.25)
        if not btn.value:
            led_off()
            return
    
    anim_group = displayio.Group()
    oled.root_group = anim_group
    title_label = label.Label(terminalio.FONT, text="PIXEL CAT", color=0xFFFFFF)
    title_label.anchor_point = (0.5, 0.5)
    title_label.anchored_position = (WIDTH // 2, HEIGHT // 2)
    anim_group.append(title_label)
    
    for blink in range(3):
        title_label.color = 0xFFFFFF if blink % 2 == 0 else 0x000000
        oled.refresh()
        brightness = 0.5 if blink % 2 == 0 else 0.1
        pixels.fill((int(255 * brightness), int(255 * brightness), int(255 * brightness)))
        pixels.show()
        time.sleep(0.15)
        if not btn.value:
            led_off()
            return
    
    positions = [
        (WIDTH // 2, HEIGHT // 2),
        (WIDTH // 2, HEIGHT // 2 - 5),
        (WIDTH // 2, HEIGHT // 2 - 10),
        (WIDTH // 2, HEIGHT // 2 - 15),
        (WIDTH // 2, 8),
    ]
    
    for i, pos in enumerate(positions):
        anim_group = displayio.Group()
        oled.root_group = anim_group
        title_label = label.Label(terminalio.FONT, text="Pixel Cat", color=0xFFFFFF)
        title_label.anchor_point = (0.5, 0.5)
        title_label.anchored_position = pos
        anim_group.append(title_label)
        oled.refresh()
        brightness = 0.3 + (i / len(positions)) * 0.2
        pixels.fill((int(255 * brightness), int(255 * brightness), int(255 * brightness)))
        pixels.show()
        time.sleep(0.16)
        if not btn.value:
            led_off()
            return
    
    led_off()

# Start Screen
def show_start_screen():
    main_group = displayio.Group()
    oled.root_group = main_group
    cat_pixels = [
        [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,0,0,0,0,0,0,1,1,0,0,0],
        [0,0,1,1,1,1,0,0,0,0,1,1,1,1,0,0],
        [0,0,1,1,1,1,1,1,1,1,1,1,1,1,0,0],
        [0,0,1,1,1,1,1,1,1,1,1,1,1,0,0,0],
        [0,0,1,1,0,1,1,1,1,1,1,0,1,1,0,0],
        [1,1,1,1,0,1,1,1,1,1,1,0,1,1,1,1],
        [0,0,1,1,1,1,1,1,1,1,1,1,1,1,0,0],
        [1,1,1,1,1,0,1,1,1,1,0,1,1,1,1,1],
        [0,0,1,1,1,1,0,1,1,0,1,1,1,1,0,0],
        [0,1,1,1,1,1,1,0,0,1,1,1,1,1,1,0],
        [0,0,0,0,1,1,1,1,1,1,1,1,0,0,0,0],
        [0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    ]
    bitmap = displayio.Bitmap(16,16,2)
    palette = displayio.Palette(2)
    palette[0] = 0x000000
    palette[1] = 0xFFFFFF
    tile_grid = displayio.TileGrid(bitmap, pixel_shader=palette, x=(WIDTH-16)//2, y=20)
    main_group.append(tile_grid)
    for y in range(16):
        for x in range(16):
            bitmap[x,y] = cat_pixels[y][x]
        oled.refresh()
        time.sleep(0.02)
    title_label = label.Label(terminalio.FONT, text="Pixel Cat", color=0xFFFFFF)
    title_label.anchor_point = (0.5,0)
    title_label.anchored_position = (WIDTH//2,0)
    main_group.append(title_label)
    start_label = label.Label(terminalio.FONT, text="[ Start ]", color=0xFFFFFF)
    start_label.anchor_point = (0.5,0)
    start_label.anchored_position = (WIDTH//2,50)
    main_group.append(start_label)
    oled.refresh()
    blink_interval = 0.5
    last_blink = time.monotonic()
    show_start = True
    while not btn.value:
        time.sleep(0.01)
    time.sleep(0.2)
    start_pressed = False
    while not start_pressed:
        now = time.monotonic()
        if now - last_blink > blink_interval:
            show_start = not show_start
            start_label.color = 0xFFFFFF if show_start else 0x000000
            oled.refresh()
            last_blink = now
        for i in range(NUM_PIXELS):
            pixels.fill((0, 0, 0))
            pixels[i] = (255, 255, 255)
            pixels.show()
            time.sleep(0.016)
            if not btn.value:
                start_pressed = True
                break
    led_off()
    while not btn.value:
        time.sleep(0.01)
    time.sleep(0.3)

# Difficulty Menu
def difficulty_menu():
    menu_group = displayio.Group()
    oled.root_group = menu_group
    options = ["Easy","Medium","Hard"]
    current_index = 0
    title = label.Label(terminalio.FONT, text="Select Mode", color=0xFFFFFF)
    title.anchor_point = (0.5,0)
    title.anchored_position = (oled.width//2,5)
    menu_group.append(title)
    option_label = label.Label(terminalio.FONT, text="> " + options[current_index], color=0xFFFFFF)
    option_label.anchor_point = (0.5,0.5)
    option_label.anchored_position = (oled.width//2, oled.height//2)
    menu_group.append(option_label)
    oled.refresh()
    try:
        encoder = Encoder(board.D2, board.D3)
    except ValueError:
        import gc
        gc.collect()
        time.sleep(0.1)
        encoder = Encoder(board.D2, board.D3)
    while not btn.value:
        time.sleep(0.01)
    time.sleep(0.3)
    last_confirm_state = btn.value
    while True:
        delta = encoder.update()
        if delta:
            current_index = (current_index + delta) % len(options)
            option_label.text = "> " + options[current_index]
            oled.refresh()
        current_confirm_state = btn.value
        if not current_confirm_state and last_confirm_state:
            time.sleep(0.2)
            while not btn.value:
                time.sleep(0.01)
            time.sleep(0.3)
            encoder.cleanup()
            return options[current_index]
        last_confirm_state = current_confirm_state
        time.sleep(0.01)

# Sprite Data
cat_bitmap_data = [
    "0111111111111110", 
    "0110000000000110",
    "0011111111111100",
    "1100000000000011",  
    "1100110000110011",  
    "1100111011110011",  
    "1101111111111011",  
    "1101101111011011",  
    "0110111111110110",  
    "0110111111110110",  
    "0011111111111100",  
    "0011111111111100",  
    "0011111111111100",  
    "0001111111111000",  
    "0001100000011000",  
    "0001100000011000", 
]
fish_bitmap_data = [
    "0000111111100000",
    "0011111111110000",
    "1111111011111110",
    "1111111111111111",
    "1111111111111111",
    "1111111011111110",
    "0011111111110000",
    "0000111111100000",
]
bomb_bitmap_data = [
    "00011000",
    "00111100",
    "01111110",
    "11101111",
    "11111111",
    "01111110",
    "00111100",
    "00011000",
]
stone_bitmap_data = [
    "001111111100",
    "011111111110",
    "111111111111",
]

def create_sprite(data, width, height):
    sprite_bitmap = displayio.Bitmap(width, height, 2)
    sprite_palette = displayio.Palette(2)
    sprite_palette[0] = 0x000000
    sprite_palette[1] = 0xFFFFFF
    sprite_palette.make_transparent(0)
    for row in range(height):
        for col in range(width):
            if data[row][col] == "1":
                sprite_bitmap[col, row] = 1
    return sprite_bitmap, sprite_palette

# Game Object
class GameObject:
    def __init__(self, x, y, bitmap, palette, obj_type):
        self.x = x
        self.y = y
        self.tile = displayio.TileGrid(bitmap, pixel_shader=palette, x=int(x), y=int(y))
        self.type = obj_type
        self.active = True
        self.width = bitmap.width
        self.height = bitmap.height
        self.is_ground_obstacle = False
        self.spawn_time = time.monotonic()
    def update(self, speed):
        if not self.is_ground_obstacle:
            self.y += speed
            self.tile.y = int(self.y)
            if self.y > HEIGHT:
                self.active = False
    def check_lifetime(self, current_time, lifetime=1.0):
        if self.is_ground_obstacle:
            if current_time - self.spawn_time > lifetime:
                self.active = False
                return True
        return False
    def check_collision(self, cat_x, cat_y, cat_w, cat_h):
        tolerance = 2
        return (self.x + tolerance < cat_x + cat_w - tolerance and 
                self.x + self.width - tolerance > cat_x + tolerance and
                self.y + tolerance < cat_y + cat_h - tolerance and
                self.y + self.height - tolerance > cat_y + tolerance)
    def check_head_collision(self, cat_x, cat_y, cat_w):
        head_height = 5
        tolerance = 2
        return (self.x + tolerance < cat_x + cat_w - tolerance and 
                self.x + self.width - tolerance > cat_x + tolerance and
                self.y + tolerance < cat_y + head_height and
                self.y + self.height - tolerance > cat_y)

def show_game_over(score, success=False, level=1):
    over_group = displayio.Group()
    oled.root_group = over_group
    if success:
        title = label.Label(terminalio.FONT, text="YOU WIN!", color=0xFFFFFF)
        led_all_green()
        buzzer_success()
    else:
        title = label.Label(terminalio.FONT, text="GAME OVER", color=0xFFFFFF)
        led_all_red()
        buzzer_fail()
    title.anchor_point = (0.5, 0.5)
    title.anchored_position = (WIDTH//2, HEIGHT//2 - 20)
    over_group.append(title)
    level_label = label.Label(terminalio.FONT, text=f"Level:{level}/10", color=0xFFFFFF)
    level_label.anchor_point = (0.5, 0.5)
    level_label.anchored_position = (WIDTH//2, HEIGHT//2 - 5)
    over_group.append(level_label)
    score_label = label.Label(terminalio.FONT, text=f"Score:{score}", color=0xFFFFFF)
    score_label.anchor_point = (0.5, 0.5)
    score_label.anchored_position = (WIDTH//2, HEIGHT//2 + 8)
    over_group.append(score_label)
    back = label.Label(terminalio.FONT, text="[Go Back]", color=0xFFFFFF)
    back.anchor_point = (0.5, 0.5)
    back.anchored_position = (WIDTH//2, HEIGHT//2 + 21)
    over_group.append(back)
    oled.refresh()
    while not btn.value:
        time.sleep(0.01)
    time.sleep(0.3)
    last_btn = btn.value
    while True:
        current_btn = btn.value
        if not current_btn and last_btn:
            time.sleep(0.2)
            while not btn.value:
                time.sleep(0.01)
            led_off()
            return
        last_btn = current_btn
        time.sleep(0.01)

def show_level_complete(level):
    group = displayio.Group()
    oled.root_group = group
    title = label.Label(terminalio.FONT, text=f"Level {level}", color=0xFFFFFF)
    title.anchor_point = (0.5, 0.5)
    title.anchored_position = (WIDTH//2, HEIGHT//2 - 8)
    group.append(title)
    complete = label.Label(terminalio.FONT, text="Complete!", color=0xFFFFFF)
    complete.anchor_point = (0.5, 0.5)
    complete.anchored_position = (WIDTH//2, HEIGHT//2 + 5)
    group.append(complete)
    oled.refresh()
    buzzer_success()
    for _ in range(2):
        led_all_green()
        time.sleep(0.2)
        led_off()
        time.sleep(0.2)
    time.sleep(0.5)

def show_high_scores(difficulty):
    score_group = displayio.Group()
    oled.root_group = score_group
    title = label.Label(terminalio.FONT, text=f"{difficulty} Records", color=0xFFFFFF)
    title.anchor_point = (0.5, 0)
    title.anchored_position = (WIDTH//2, 2)
    score_group.append(title)
    subtitle = label.Label(terminalio.FONT, text="Best Times:", color=0xFFFFFF)
    subtitle.anchor_point = (0.5, 0)  # Center anchor point
    subtitle.anchored_position = (WIDTH//2, 20)  # Center horizontally
    score_group.append(subtitle)
    scores = high_scores.get(difficulty)
    if len(scores) == 0:
        no_score = label.Label(terminalio.FONT, text="No records yet!", color=0xFFFFFF)
        no_score.anchor_point = (0.5, 0.5)
        no_score.anchored_position = (WIDTH//2, HEIGHT//2)
        score_group.append(no_score)
    else:
        medals = ["1st", "2nd", "3rd"]
        y_pos = 32  
        for i, time_val in enumerate(scores):
            time_str = high_scores.format_time(time_val)
            score_text = f"{medals[i]}: {time_str}"
            score_label = label.Label(terminalio.FONT, text=score_text, color=0xFFFFFF)
            score_label.anchor_point = (0.5, 0)  # Center anchor point
            score_label.anchored_position = (WIDTH//2, y_pos)  # Center horizontally
            score_group.append(score_label)
            y_pos += 12  
    prompt = label.Label(terminalio.FONT, text="[Press to continue]", color=0xFFFFFF)
    prompt.anchor_point = (0.5, 0)
    prompt.anchored_position = (WIDTH//2, HEIGHT - 12)
    score_group.append(prompt)
    oled.refresh()
    for _ in range(3):
        led_all_green()
        time.sleep(0.2)
        led_off()
        time.sleep(0.2)
    while not btn.value:
        time.sleep(0.01)
    time.sleep(0.3)
    last_btn = btn.value
    while True:
        current_btn = btn.value
        if not current_btn and last_btn:
            time.sleep(0.2)
            while not btn.value:
                time.sleep(0.01)
            return
        last_btn = current_btn
        time.sleep(0.01)

def run_level(level, fish_target, time_limit, difficulty_params, total_score):
    game_group = displayio.Group()
    oled.root_group = game_group
    bg_bitmap = displayio.Bitmap(WIDTH, HEIGHT, 2)
    bg_palette = displayio.Palette(2)
    bg_palette[0] = 0x000000
    bg_palette[1] = 0xFFFFFF
    bg_tile = displayio.TileGrid(bg_bitmap, pixel_shader=bg_palette)
    game_group.append(bg_tile)
    ground_y = HEIGHT - 2
    bg_bitmap.fill(0)
    for x in range(WIDTH):
        bg_bitmap[x, ground_y] = 1
    for x in range(WIDTH):
        for y in range(10):
            bg_bitmap[x, y] = 0
    cat_sprite_bitmap, cat_sprite_palette = create_sprite(cat_bitmap_data, 16, 16)
    cat_tile = displayio.TileGrid(cat_sprite_bitmap, pixel_shader=cat_sprite_palette, x=56, y=HEIGHT-18)
    game_group.append(cat_tile)
    level_label = label.Label(terminalio.FONT, text=f"L:{level}", color=0xFFFFFF)
    level_label.x = 1
    level_label.y = 8
    game_group.append(level_label)
    time_label = label.Label(terminalio.FONT, text=f"T:{time_limit}", color=0xFFFFFF)
    time_label.x = WIDTH // 2 - 12
    time_label.y = 8
    game_group.append(time_label)
    target_label = label.Label(terminalio.FONT, text=f"0/{fish_target}", color=0xFFFFFF)
    target_label.x = WIDTH - 24
    target_label.y = 8
    game_group.append(target_label)
    cat_x = 56
    ground_level = HEIGHT - 18
    cat_y = ground_level
    vel_y = 0
    on_ground = True
    JUMP_VELOCITY = -4
    GRAVITY = 0.5
    level_score = 0
    game_objects = []
    fish_bitmap, fish_palette = create_sprite(fish_bitmap_data, 16, 8)
    bomb_bitmap, bomb_palette = create_sprite(bomb_bitmap_data, 8, 8)
    stone_bitmap, stone_palette = create_sprite(stone_bitmap_data, 12, 3)
    while not btn.value:
        time.sleep(0.01)
    time.sleep(0.2)
    last_jump = btn.value
    start_time = time.monotonic()
    oled.refresh()
    time.sleep(0.5)
    print(f"Level {level} start! Target:{fish_target} Time:{time_limit}s")
    while True:
        current_time = time.monotonic()
        elapsed = current_time - start_time
        remaining = int(time_limit - elapsed)
        if remaining <= 0:
            if level_score >= fish_target:
                return {"success": True, "score": total_score + level_score, "time": elapsed}
            else:
                return {"success": False, "score": total_score + level_score, "time": elapsed}
        if level_score >= fish_target:
            return {"success": True, "score": total_score + level_score, "time": elapsed}
        time_label.text = f"T:{remaining}"
        target_label.text = f"{level_score}/{fish_target}"
        ax, ay, az = read_accel()
        tilt = ax
        if abs(tilt) > difficulty_params["dead_zone"]:
            vel_x = (tilt / difficulty_params["accel_sensitivity"]) * difficulty_params["move_speed"]
            cat_x += vel_x
            cat_x = max(0, min(WIDTH - 16, cat_x))
        current_jump = btn.value
        if not current_jump and last_jump and on_ground:
            vel_y = JUMP_VELOCITY
            on_ground = False
        last_jump = current_jump
        if not on_ground:
            vel_y += GRAVITY
            cat_y += vel_y
            if cat_y >= ground_level:
                cat_y = ground_level
                vel_y = 0
                on_ground = True
        cat_tile.x = int(cat_x)
        cat_tile.y = int(cat_y)
        if random.random() < difficulty_params["fish_spawn_rate"]:
            x = random.randint(0, WIDTH - 16)
            fish_obj = GameObject(x, 12, fish_bitmap, fish_palette, "fish")
            game_objects.append(fish_obj)
            game_group.append(fish_obj.tile)
        if random.random() < difficulty_params["bomb_spawn_rate"]:
            x = random.randint(0, WIDTH - 8)
            bomb_obj = GameObject(x, 12, bomb_bitmap, bomb_palette, "bomb")
            game_objects.append(bomb_obj)
            game_group.append(bomb_obj.tile)
        if difficulty_params["stone_spawn_rate"] > 0 and elapsed >= difficulty_params["stone_delay"]:
            if random.random() < difficulty_params["stone_spawn_rate"]:
                x = random.randint(0, WIDTH - 12)
                stone_obj = GameObject(x, ground_y - 3, stone_bitmap, stone_palette, "stone")
                stone_obj.is_ground_obstacle = True
                game_objects.append(stone_obj)
                game_group.append(stone_obj.tile)
        for obj in game_objects[:]:
            if not obj.active:
                game_group.remove(obj.tile)
                game_objects.remove(obj)
                continue
            if obj.type == "stone":
                if obj.check_lifetime(current_time, 1.0):
                    game_group.remove(obj.tile)
                    game_objects.remove(obj)
                    continue
            if not obj.is_ground_obstacle:
                obj.update(difficulty_params["fall_speed"])
            if obj.type == "fish":
                if obj.check_head_collision(cat_x, cat_y, 16):
                    level_score += 1
                    obj.active = False
                    game_group.remove(obj.tile)
                    game_objects.remove(obj)
            elif obj.type == "bomb":
                if obj.check_collision(cat_x, cat_y, 16, 16):
                    return {"success": False, "score": total_score + level_score, "time": elapsed}
            elif obj.type == "stone":
                if on_ground and obj.check_collision(cat_x, cat_y, 16, 16):
                    return {"success": False, "score": total_score + level_score, "time": elapsed}
        oled.refresh()
        time.sleep(0.015)

def run_game(difficulty):
    TOTAL_LEVELS = 10
    if difficulty == "Easy":
        # Super easy mode!
        base_params = {
            "base_time": 60,        # 60 seconds
            "base_fish": 2,         # 2 fish starting
            "accel_sensitivity": 25, 
            "move_speed": 10.0,     # Slower and more stable movement
            "dead_zone": 0.8,       # More responsive
            "bomb_spawn_rate": 0,   # No bombs
            "stone_spawn_rate": 0,  # No stones
            "stone_delay": 999
        }
    elif difficulty == "Medium":
        base_params = {"base_time": 35, "base_fish": 4, "accel_sensitivity": 18, "move_speed": 14.0, "dead_zone": 1.0, "bomb_spawn_rate": 0.006, "stone_spawn_rate": 0.004, "stone_delay": 10}
    else:
        base_params = {"base_time": 30, "base_fish": 5, "accel_sensitivity": 15, "move_speed": 16.0, "dead_zone": 1.0, "bomb_spawn_rate": 0.008, "stone_spawn_rate": 0.006, "stone_delay": 5}
    total_score = 0
    total_time = 0
    for level in range(1, TOTAL_LEVELS + 1):
        time_limit = max(15, base_params["base_time"] - (level - 1) * 2)
        fish_target = base_params["base_fish"] + (level - 1)
        level_params = {
            "accel_sensitivity": base_params["accel_sensitivity"],
            "move_speed": base_params["move_speed"],
            "dead_zone": base_params["dead_zone"],
            "fish_spawn_rate": 0.03 + (level - 1) * 0.003,  
            "bomb_spawn_rate": base_params["bomb_spawn_rate"] * (1 + (level - 1) * 0.2),
            "stone_spawn_rate": base_params["stone_spawn_rate"],
            "stone_delay": base_params["stone_delay"],
            "fall_speed": 0.8 + (level - 1) * 0.2  
        }
        result = run_level(level, fish_target, time_limit, level_params, total_score)
        if result["success"]:
            total_score = result["score"]
            total_time += result["time"]
            if level == TOTAL_LEVELS:
                high_scores.add(difficulty, total_time)
                show_game_over(total_score, success=True, level=level)
                show_high_scores(difficulty)
                return
            show_level_complete(level)
        else:
            show_game_over(result["score"], success=False, level=level)
            return

opening_animation()
while True:
    show_start_screen()
    difficulty = difficulty_menu()
    print(f"Difficulty: {difficulty}")
    run_game(difficulty)