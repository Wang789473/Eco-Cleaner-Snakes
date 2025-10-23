import tkinter as tk
import random as rand
from PIL import Image, ImageTk
import time

# --- 1. Game Configuration ---
WINDOW_TITLE = "Eco Cleaner Snakes (2 Players - Multi Trash)"
MAP_WIDTH = 35
MAP_HEIGHT = 25
BLOCK_SIZE = 30
WIDTH = MAP_WIDTH * BLOCK_SIZE
HEIGHT = MAP_HEIGHT * BLOCK_SIZE
# --- Boost Settings ---
BOOST_SPEED = 80  # Speed when boosting (milliseconds)
BOOST_DURATION = 3.0  # Boost duration (seconds)
BOOST_COOLDOWN = 5.0  # Boost cooldown time (seconds)
# --- Cooldown display configuration ---
COOLDOWN_BAR_WIDTH = 80
COOLDOWN_BAR_HEIGHT = 8
COOLDOWN_BAR_MARGIN = 5

BG_COLOR = "#88CC88"

# --- Snake Colors and Styles ---
SNAKE1_COLOR = "#3333FF"  # Player 1: Blue
SNAKE1_HEAD_COLOR = "#0000AA"
SNAKE1_PATTERN_COLOR = "#6666FF"

SNAKE2_COLOR = "#FF3333"  # Player 2: Red
SNAKE2_HEAD_COLOR = "#AA0000"
SNAKE2_PATTERN_COLOR = "#FF6666"

# Trash image list
TRASH_IMAGE_FILES = ["trash1.png", "trash2.png", "trash3.png", "trash4.png", "trash5.png",
                     "trash6.png", "trash7.png", "trash8.png", "trash9.png"]
trash_images = []

# Game settings
MAX_TRASH_COUNT = 4

# Player initial positions
START_X1, START_Y1 = int(MAP_WIDTH / 4), int(MAP_HEIGHT / 2) - 1
START_X2, START_Y2 = int(MAP_WIDTH * 3 / 4), int(MAP_HEIGHT / 2) - 1

# Key codes
KEY_LEFT, KEY_UP, KEY_RIGHT, KEY_DOWN = 37, 38, 39, 40
KEY_W, KEY_A, KEY_S, KEY_D = 87, 65, 83, 68

SPEED = 180
START_TEXT = "Player 1: WASD   Player 2: Arrow Keys\nPress any key to start cleaning!"
GAMEOVER_TEXT = "Game Over\nPress any key to restart"

# --- 2. Game Global Variables ---
trashes = []

# Player 1 (Blue - WASD)
snake1 = {
    "body": [[START_X1, START_Y1 + 2], [START_X1, START_Y1 + 1], [START_X1, START_Y1]],
    "direction": 0,
    "score": 0,
    "boost_active": False,
    "boost_end_time": 0,
    "boost_cooldown_end": 0,
    "last_update_time": 0
}

# Player 2 (Red - Arrow Keys)
snake2 = {
    "body": [[START_X2, START_Y2 + 2], [START_X2, START_Y2 + 1], [START_X2, START_Y2]],
    "direction": 0,
    "score": 0,
    "boost_active": False,
    "boost_end_time": 0,
    "boost_cooldown_end": 0,
    "last_update_time": 0
}

startFlag = False
gameoverFlag = False
speed = SPEED
score_text_ids = {"p1": None, "p2": None}
in_start_menu = True  # Start menu state

# --- 3. Tkinter Initialization ---
root = tk.Tk()
root.title(WINDOW_TITLE)
root.resizable(False, False)

canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=BG_COLOR)
canvas.pack()
canvas.focus_set()

# Button references
start_button_id = None
menu_button_id = None


# --- 4. Game Core Functions ---
def show_start_menu():
    """Display start menu with properly sized rules box (修复规则框过小问题)"""
    global in_start_menu, start_button_id

    canvas.delete("all")
    in_start_menu = True

    # Background
    canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="#2C5530", outline="")

    # Title
    canvas.create_text(
        WIDTH // 2, 80,
        text="ECO CLEANER SNAKES",
        fill="#88CC88",
        font=("Arial", 32, "bold")
    )

    # Subtitle
    canvas.create_text(
        WIDTH // 2, 130,
        text="2 Player Battle Game",
        fill="#CCFFCC",
        font=("Arial", 18, "italic")
    )

    # Rules Box - 显著增大规则框的宽度和高度，确保完全容纳文字
    rules_box = canvas.create_rectangle(
        WIDTH // 2 - 280, 170,  # 宽度增加60像素（左右各30）
        WIDTH // 2 + 280, 480,  # 高度增加50像素，顶部上移10像素
        fill="#446644", outline="#88CC88", width=3
    )

    # Rules Text - 优化文字布局
    rules = [
        "🎮 GAME RULES 🎮",
        "",
        "• Two snakes compete to clean up trash in the environment",
        "• Eat trash to grow longer and earn points",
        "• Avoid walls, yourself, and the other snake",
        "• Game ends when any snake crashes",
        "",
        "🎯 CONTROLS 🎯",
        "• BLUE SNAKE (Player 1): WASD Keys | Boost: V",
        "• RED SNAKE (Player 2): Arrow Keys | Boost: B",
        "",
        "🏆 WINNING 🏆",
        "• Player with highest score when game ends wins!"
    ]

    for i, line in enumerate(rules):
        color = "#FFFFFF" if "🎮" not in line and "🎯" not in line and "🏆" not in line else "#FFD700"
        font_size = 12 if "🎮" not in line and "🎯" not in line and "🏆" not in line else 14
        font_weight = "normal" if "🎮" not in line and "🎯" not in line and "🏆" not in line else "bold"

        canvas.create_text(
            WIDTH // 2, 200 + i * 22,  # 优化文字起始位置
            text=line,
            fill=color,
            font=("Arial", font_size, font_weight),
            justify=tk.CENTER,
            width=500  # 限制文本宽度，防止过长行溢出
        )

    # Start Button - 调整按钮位置
    start_button_id = canvas.create_rectangle(
        WIDTH // 2 - 80, 500,  # 与规则框保持适当距离
        WIDTH // 2 + 80, 550,
        fill="#44AA44", outline="#88CC88", width=2,
        tags="start_button"
    )

    canvas.create_text(
        WIDTH // 2, 525,
        text="START GAME",
        fill="#FFFFFF",
        font=("Arial", 18, "bold"),
        tags="start_button_text"
    )

    # Button bindings
    canvas.tag_bind("start_button", "<Button-1>", start_game_from_menu)
    canvas.tag_bind("start_button_text", "<Button-1>", start_game_from_menu)
    canvas.tag_bind("start_button", "<Enter>", lambda e: canvas.itemconfig(start_button_id, fill="#55BB55"))
    canvas.tag_bind("start_button", "<Leave>", lambda e: canvas.itemconfig(start_button_id, fill="#44AA44"))


def start_game_from_menu(event=None):
    """Start the game from the menu"""
    global in_start_menu, startFlag
    in_start_menu = False
    startFlag = True

    # Initial direction
    snake1["direction"] = KEY_A  # Blue starts left
    snake2["direction"] = KEY_LEFT  # Red starts left

    canvas.delete("all")
    initialize_game()
    update()


def initialize_game():
    """Initialize game state for new game"""
    global trashes, speed, gameoverFlag, startFlag

    trashes = []
    fillTrashesToMax()

    # Reset Player 1
    snake1["body"] = [[START_X1, START_Y1 + 2], [START_X1, START_Y1 + 1], [START_X1, START_Y1]]
    snake1["direction"] = KEY_A
    snake1["score"] = 0
    snake1["boost_active"] = False
    snake1["boost_end_time"] = 0
    snake1["boost_cooldown_end"] = 0
    snake1["last_update_time"] = time.time()

    # Reset Player 2
    snake2["body"] = [[START_X2, START_Y2 + 2], [START_X2, START_Y2 + 1], [START_X2, START_Y2]]
    snake2["direction"] = KEY_LEFT
    snake2["score"] = 0
    snake2["boost_active"] = False
    snake2["boost_end_time"] = 0
    snake2["boost_cooldown_end"] = 0
    snake2["last_update_time"] = time.time()

    # Reset other states
    speed = SPEED
    gameoverFlag = False

    # Draw initial elements
    drawSnake(snake1["body"], SNAKE1_COLOR, SNAKE1_HEAD_COLOR, SNAKE1_PATTERN_COLOR)
    drawSnake(snake2["body"], SNAKE2_COLOR, SNAKE2_HEAD_COLOR, SNAKE2_PATTERN_COLOR)
    drawAllTrashes()
    updateScores()


def drawBlock(item, color, outline_color=None, pattern=False, pattern_color=None):
    """Draw game block with styling"""
    x = item[0] * BLOCK_SIZE
    y = item[1] * BLOCK_SIZE

    # Main block
    block_id = canvas.create_rectangle(
        x, y, x + BLOCK_SIZE, y + BLOCK_SIZE,
        fill=color, outline=outline_color or color, width=2
    )

    # Add pattern
    if pattern and pattern_color:
        pattern_margin = BLOCK_SIZE // 4
        canvas.create_oval(
            x + pattern_margin, y + pattern_margin,
            x + BLOCK_SIZE - pattern_margin, y + BLOCK_SIZE - pattern_margin,
            fill=pattern_color, outline=""
        )


def drawSnakeHead(item, head_color, outline_color):
    """Draw styled snake head"""
    x = item[0] * BLOCK_SIZE
    y = item[1] * BLOCK_SIZE

    # Head base
    canvas.create_rectangle(
        x, y, x + BLOCK_SIZE, y + BLOCK_SIZE,
        fill=head_color, outline=outline_color, width=2
    )

    # Eyes
    eye_size = BLOCK_SIZE // 5
    eye_margin = BLOCK_SIZE // 3

    # Left eye
    canvas.create_oval(
        x + eye_margin, y + eye_margin,
        x + eye_margin + eye_size, y + eye_margin + eye_size,
        fill="white", outline=""
    )
    # Right eye
    canvas.create_oval(
        x + BLOCK_SIZE - eye_margin - eye_size, y + eye_margin,
        x + BLOCK_SIZE - eye_margin, y + eye_margin + eye_size,
        fill="white", outline=""
    )


def drawSnake(snake_body, snake_color, head_color, pattern_color):
    """Draw complete snake"""
    for i, item in enumerate(snake_body):
        if i == 0:
            drawSnakeHead(item, head_color, snake_color)
        else:
            pattern = (i % 2 == 0)
            drawBlock(item, snake_color, snake_color, pattern, pattern_color)


def drawTrash(trash_info):
    """Draw single trash item"""
    x, y = trash_info["position"]
    img_x = x * BLOCK_SIZE
    img_y = y * BLOCK_SIZE
    img = trash_images[trash_info["image_index"]]
    trash_id = canvas.create_image(img_x, img_y, anchor=tk.NW, image=img)
    trash_info["id"] = trash_id


def drawAllTrashes():
    """Draw all trash items"""
    # Delete previous trash
    for trash in trashes:
        if "id" in trash and trash["id"]:
            canvas.delete(trash["id"])
    # Draw new trash
    for trash in trashes:
        drawTrash(trash)


def updateScores():
    """Update and display scores with boost info"""
    current_time = time.time()

    # Delete old elements
    if score_text_ids["p1"]:
        canvas.delete(score_text_ids["p1"])
    if score_text_ids["p2"]:
        canvas.delete(score_text_ids["p2"])
    canvas.delete("cooldown_bar")
    canvas.delete("cooldown_text")

    # Player 1 cooldown state
    p1_cooldown_remaining = max(0, snake1["boost_cooldown_end"] - current_time)
    p1_can_boost = p1_cooldown_remaining <= 0

    # Player 2 cooldown state
    p2_cooldown_remaining = max(0, snake2["boost_cooldown_end"] - current_time)
    p2_can_boost = p2_cooldown_remaining <= 0

    # Player 1 status text
    if snake1["boost_active"]:
        p1_status = " 🚀Boosting!"
        p1_color = "#00FFFF"
    elif p1_can_boost:
        p1_status = " ✓Ready"
        p1_color = SNAKE1_COLOR
    else:
        p1_status = f" ⏳{p1_cooldown_remaining:.1f}s"
        p1_color = "#888888"

    # Player 2 status text
    if snake2["boost_active"]:
        p2_status = " 🚀Boosting!"
        p2_color = "#FFFF00"
    elif p2_can_boost:
        p2_status = " ✓Ready"
        p2_color = SNAKE2_COLOR
    else:
        p2_status = f" ⏳{p2_cooldown_remaining:.1f}s"
        p2_color = "#888888"

    # Draw scores
    score_text_ids["p1"] = canvas.create_text(
        100, 20, fill=p1_color, font=("Arial", 14, "bold"),
        text=f"P1: {snake1['score']}{p1_status}"
    )
    score_text_ids["p2"] = canvas.create_text(
        WIDTH - 100, 20, fill=p2_color, font=("Arial", 14, "bold"),
        text=f"P2: {snake2['score']}{p2_status}"
    )

    # Draw cooldown bars
    draw_cooldown_bars(current_time)


def draw_cooldown_bars(current_time):
    """Draw cooldown progress bars"""
    # Player 1 cooldown progress
    p1_cooldown_total = BOOST_DURATION + BOOST_COOLDOWN
    p1_cooldown_elapsed = current_time - (snake1["boost_cooldown_end"] - p1_cooldown_total)
    p1_cooldown_progress = min(1.0, max(0.0, p1_cooldown_elapsed / p1_cooldown_total))

    # Player 2 cooldown progress
    p2_cooldown_total = BOOST_DURATION + BOOST_COOLDOWN
    p2_cooldown_elapsed = current_time - (snake2["boost_cooldown_end"] - p2_cooldown_total)
    p2_cooldown_progress = min(1.0, max(0.0, p2_cooldown_elapsed / p2_cooldown_total))

    # Player 1 cooldown bar
    p1_bar_x = 100 - COOLDOWN_BAR_WIDTH // 2
    p1_bar_y = 45
    canvas.create_rectangle(
        p1_bar_x, p1_bar_y,
        p1_bar_x + COOLDOWN_BAR_WIDTH, p1_bar_y + COOLDOWN_BAR_HEIGHT,
        fill="#444444", outline="#666666", width=1,
        tags="cooldown_bar"
    )
    # Progress color
    if snake1["boost_active"]:
        bar_color = "#00FFFF"
    elif p1_cooldown_progress >= 1.0:
        bar_color = "#00FF00"
    else:
        bar_color = "#FFAA00"
    canvas.create_rectangle(
        p1_bar_x, p1_bar_y,
        p1_bar_x + COOLDOWN_BAR_WIDTH * p1_cooldown_progress, p1_bar_y + COOLDOWN_BAR_HEIGHT,
        fill=bar_color, outline="",
        tags="cooldown_bar"
    )

    # Player 2 cooldown bar
    p2_bar_x = WIDTH - 100 - COOLDOWN_BAR_WIDTH // 2
    p2_bar_y = 45
    canvas.create_rectangle(
        p2_bar_x, p2_bar_y,
        p2_bar_x + COOLDOWN_BAR_WIDTH, p2_bar_y + COOLDOWN_BAR_HEIGHT,
        fill="#444444", outline="#666666", width=1,
        tags="cooldown_bar"
    )
    # Progress color
    if snake2["boost_active"]:
        bar_color = "#FFFF00"
    elif p2_cooldown_progress >= 1.0:
        bar_color = "#00FF00"
    else:
        bar_color = "#FFAA00"
    canvas.create_rectangle(
        p2_bar_x, p2_bar_y,
        p2_bar_x + COOLDOWN_BAR_WIDTH * p2_cooldown_progress, p2_bar_y + COOLDOWN_BAR_HEIGHT,
        fill=bar_color, outline="",
        tags="cooldown_bar"
    )

    # Boost key hints
    canvas.create_text(
        p1_bar_x + COOLDOWN_BAR_WIDTH // 2, p2_bar_y + 20,
        text="[V] Boost", fill="#CCCCCC", font=("Arial", 10),
        tags="cooldown_text"
    )
    canvas.create_text(
        p2_bar_x + COOLDOWN_BAR_WIDTH // 2, p2_bar_y + 20,
        text="[B] Boost", fill="#CCCCCC", font=("Arial", 10),
        tags="cooldown_text"
    )


def generateSingleTrash():
    """Generate new trash (not on snake bodies)"""
    while True:
        new_trash_pos = [rand.randint(0, MAP_WIDTH - 1), rand.randint(0, MAP_HEIGHT - 1)]
        if new_trash_pos not in snake1["body"] and new_trash_pos not in snake2["body"]:
            return {
                "position": new_trash_pos,
                "image_index": rand.randint(0, len(trash_images) - 1),
                "id": None
            }


def fillTrashesToMax():
    """Keep trash count at MAX_TRASH_COUNT"""
    current_trash_count = len(trashes)
    if current_trash_count < MAX_TRASH_COUNT:
        need_count = MAX_TRASH_COUNT - current_trash_count
        for _ in range(need_count):
            trashes.append(generateSingleTrash())


def checkTrashCollision(head, snake):
    """Check if snake ate trash"""
    global trashes
    for i, trash in enumerate(trashes):
        if head == trash["position"]:
            # Add point
            snake["score"] += 1
            # Remove eaten trash
            if "id" in trash and trash["id"]:
                canvas.delete(trash["id"])
            del trashes[i]
            # Add new trash
            trashes.append(generateSingleTrash())
            # Grow snake
            snake["body"].append(snake["body"][-1][:])
            # Increase speed
            global speed
            if speed > 60:
                speed -= 2
            return True
    return False


def gameUpdate():
    """Update game state"""
    current_time = time.time()

    # Update Player 1
    snake1_speed = BOOST_SPEED if snake1["boost_active"] else speed
    if current_time - snake1["last_update_time"] >= snake1_speed / 1000.0:
        tail1 = snake1["body"].pop()
        drawBlock(tail1, color=BG_COLOR)
        head1 = [snake1["body"][0][0], snake1["body"][0][1]]
        snake1["body"].insert(0, head1)
        # Move head
        if snake1["direction"] == KEY_A:
            head1[0] -= 1
        elif snake1["direction"] == KEY_W:
            head1[1] -= 1
        elif snake1["direction"] == KEY_D:
            head1[0] += 1
        elif snake1["direction"] == KEY_S:
            head1[1] += 1
        drawSnake(snake1["body"], SNAKE1_COLOR, SNAKE1_HEAD_COLOR, SNAKE1_PATTERN_COLOR)
        snake1["last_update_time"] = current_time

    # Update Player 2
    snake2_speed = BOOST_SPEED if snake2["boost_active"] else speed
    if current_time - snake2["last_update_time"] >= snake2_speed / 1000.0:
        tail2 = snake2["body"].pop()
        drawBlock(tail2, color=BG_COLOR)
        head2 = [snake2["body"][0][0], snake2["body"][0][1]]
        snake2["body"].insert(0, head2)
        # Move head
        if snake2["direction"] == KEY_LEFT:
            head2[0] -= 1
        elif snake2["direction"] == KEY_UP:
            head2[1] -= 1
        elif snake2["direction"] == KEY_RIGHT:
            head2[0] += 1
        elif snake2["direction"] == KEY_DOWN:
            head2[1] += 1
        drawSnake(snake2["body"], SNAKE2_COLOR, SNAKE2_HEAD_COLOR, SNAKE2_PATTERN_COLOR)
        snake2["last_update_time"] = current_time

    # Check trash collisions
    head1 = snake1["body"][0] if snake1["body"] else None
    head2 = snake2["body"][0] if snake2["body"] else None

    if head1:
        checkTrashCollision(head1, snake1)
    if head2:
        checkTrashCollision(head2, snake2)

    # Update visuals
    drawAllTrashes()
    updateScores()

    return head1, head2


def activate_boost(snake, player_num):
    """Activate snake boost"""
    current_time = time.time()

    # Check cooldown
    if current_time < snake["boost_cooldown_end"]:
        return False

    # Activate boost
    snake["boost_active"] = True
    snake["boost_end_time"] = current_time + BOOST_DURATION
    snake["boost_cooldown_end"] = current_time + BOOST_DURATION + BOOST_COOLDOWN
    return True


def update_boost_states():
    """Update boost states"""
    current_time = time.time()

    # Player 1 boost state
    if snake1["boost_active"] and current_time >= snake1["boost_end_time"]:
        snake1["boost_active"] = False

    # Player 2 boost state
    if snake2["boost_active"] and current_time >= snake2["boost_end_time"]:
        snake2["boost_active"] = False


def draw_boost_effects():
    """Draw boost visual effects"""
    if snake1["boost_active"]:
        head = snake1["body"][0]
        x, y = head[0] * BLOCK_SIZE, head[1] * BLOCK_SIZE
        # Particles
        for i in range(3):
            offset_x = rand.randint(-5, 5)
            offset_y = rand.randint(-5, 5)
            canvas.create_oval(
                x + offset_x, y + offset_y,
                x + offset_x + 8, y + offset_y + 8,
                fill="#00FFFF", outline=""
            )

    if snake2["boost_active"]:
        head = snake2["body"][0]
        x, y = head[0] * BLOCK_SIZE, head[1] * BLOCK_SIZE
        # Particles
        for i in range(3):
            offset_x = rand.randint(-5, 5)
            offset_y = rand.randint(-5, 5)
            canvas.create_oval(
                x + offset_x, y + offset_y,
                x + offset_x + 8, y + offset_y + 8,
                fill="#FFFF00", outline=""
            )


def checkCollision(head, body, other_body):
    """Check for collisions"""
    # Wall collision
    if head[0] < 0 or head[0] >= MAP_WIDTH or head[1] < 0 or head[1] >= MAP_HEIGHT:
        return True
    # Self collision
    if body.count(head) > 1:
        return True
    # Opponent collision
    if head in other_body:
        return True
    return False


def update():
    """Main game loop"""
    global gameoverFlag

    if not gameoverFlag and startFlag:
        update_boost_states()
        head1, head2 = gameUpdate()
        draw_boost_effects()

        # Check for game over
        if (head1 and checkCollision(head1, snake1["body"], snake2["body"])) or (
                head2 and checkCollision(head2, snake2["body"], snake1["body"])):
            gameoverFlag = True

        root.after(16, update)  # ~60 FPS
    elif gameoverFlag:
        overUpdate()


def move(event):
    """Handle keyboard input"""
    global startFlag, gameoverFlag, in_start_menu

    # Start from menu
    if in_start_menu:
        start_game_from_menu()
        return

    # Restart from game over
    if not startFlag and gameoverFlag:
        if event.keycode:
            start_game_from_menu()
        return

    # Player 1 boost (V key)
    if event.keycode == 86:
        activate_boost(snake1, 1)
        return

    # Player 2 boost (B key)
    if event.keycode == 66:
        activate_boost(snake2, 2)
        return

    # Player 1 movement (WASD)
    if event.keycode in [KEY_W, KEY_A, KEY_S, KEY_D]:
        if not ((snake1["direction"] == KEY_A and event.keycode == KEY_D) or
                (snake1["direction"] == KEY_W and event.keycode == KEY_S) or
                (snake1["direction"] == KEY_D and event.keycode == KEY_A) or
                (snake1["direction"] == KEY_S and event.keycode == KEY_W)):
            snake1["direction"] = event.keycode

    # Player 2 movement (Arrow keys)
    if event.keycode in [KEY_LEFT, KEY_UP, KEY_RIGHT, KEY_DOWN]:
        if not ((snake2["direction"] == KEY_LEFT and event.keycode == KEY_RIGHT) or
                (snake2["direction"] == KEY_UP and event.keycode == KEY_DOWN) or
                (snake2["direction"] == KEY_RIGHT and event.keycode == KEY_LEFT) or
                (snake2["direction"] == KEY_DOWN and event.keycode == KEY_UP)):
            snake2["direction"] = event.keycode


def overUpdate():
    """Game over screen"""
    global startFlag, menu_button_id
    x, y = int(WIDTH / 2), int(HEIGHT / 2)

    # Determine winner
    if snake1["score"] > snake2["score"]:
        winner_text = "Player 1 Wins!"
        winner_color = SNAKE1_COLOR
    elif snake2["score"] > snake1["score"]:
        winner_text = "Player 2 Wins!"
        winner_color = SNAKE2_COLOR
    else:
        winner_text = "It's a Tie!"
        winner_color = "#FFCC00"

    # Draw game over text with proper spacing
    canvas.create_text(x, y - 50, fill=winner_color, font=("Arial", 32, "bold"), text=winner_text)
    canvas.create_text(x, y + 10, fill="#FFFFFF", font=("Arial", 24),
                       text=f"Final Score: {snake1['score']} VS {snake2['score']}")
    canvas.create_text(x, y + 70, fill="#FF0000", font=("Arial", 20), text=GAMEOVER_TEXT)

    # "Back to Menu" button
    menu_button_id = canvas.create_rectangle(
        x - 100, y + 130,
        x + 100, y + 170,
        fill="#446644", outline="#88CC88", width=2,
        tags="menu_button"
    )
    canvas.create_text(
        x, y + 150,
        text="Back to Menu",
        fill="#FFFFFF",
        font=("Arial", 14, "bold"),
        tags="menu_button_text"
    )

    # Button bindings
    canvas.tag_bind("menu_button", "<Button-1>", lambda e: show_start_menu())
    canvas.tag_bind("menu_button_text", "<Button-1>", lambda e: show_start_menu())
    canvas.tag_bind("menu_button", "<Enter>", lambda e: canvas.itemconfig(menu_button_id, fill="#557755"))
    canvas.tag_bind("menu_button", "<Leave>", lambda e: canvas.itemconfig(menu_button_id, fill="#446644"))

    startFlag = False


# --- 5. Load Trash Images ---
try:
    for img_file in TRASH_IMAGE_FILES:
        pil_img = Image.open(img_file)
        scaled_img = pil_img.resize((BLOCK_SIZE, BLOCK_SIZE), Image.Resampling.LANCZOS)
        tk_img = ImageTk.PhotoImage(scaled_img)
        trash_images.append(tk_img)
    if not trash_images:
        raise ValueError("No trash images found, please check filenames and paths")
except Exception as e:
    print(f"Image loading error: {e}")
    print("Using colored squares instead of trash images")
    trash_images = [None]


    # Fallback: colored squares for trash
    def drawTrash(trash_info):
        if trash_images[0] is None:
            x, y = trash_info["position"]
            trash_id = canvas.create_rectangle(
                x * BLOCK_SIZE, y * BLOCK_SIZE,
                (x + 1) * BLOCK_SIZE, (y + 1) * BLOCK_SIZE,
                fill="#FF5555", outline=""
            )
            trash_info["id"] = trash_id
        else:
            x, y = trash_info["position"]
            img_x = x * BLOCK_SIZE
            img_y = y * BLOCK_SIZE
            img = trash_images[trash_info["image_index"]]
            trash_id = canvas.create_image(img_x, img_y, anchor=tk.NW, image=img)
            trash_info["id"] = trash_id

# --- 6. Start Game ---
show_start_menu()
canvas.bind("<Key>", move)
root.mainloop()