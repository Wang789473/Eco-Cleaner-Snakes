import tkinter as tk
import random as rand
from PIL import Image, ImageTk

# --- 1. Game Configuration ---
WINDOW_TITLE = "Eco Cleaner Snakes (2 Players - Multi Trash)"
MAP_WIDTH = 35
MAP_HEIGHT = 25
BLOCK_SIZE = 30
WIDTH = MAP_WIDTH * BLOCK_SIZE
HEIGHT = MAP_HEIGHT * BLOCK_SIZE

BG_COLOR = "#88CC88"

# --- Enhanced Snake Colors and Styles ---
SNAKE1_COLOR = "#3333FF"  # Player 1: Blue
SNAKE1_HEAD_COLOR = "#0000AA"
SNAKE1_PATTERN_COLOR = "#6666FF"

SNAKE2_COLOR = "#FF3333"  # Player 2: Red
SNAKE2_HEAD_COLOR = "#AA0000"
SNAKE2_PATTERN_COLOR = "#FF6666"

# Trash image list (supports multiple images)
TRASH_IMAGE_FILES = ["trash1.png", "trash2.png", "trash3.png", "trash4.png", "trash5.png","trash6.png", "trash7.png", "trash8.png", "trash9.png"]
trash_images = []

# Key configuration: number of trash items on map simultaneously (adjustable, recommended 3-5)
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
# Changed to trash list (stores multiple trash items, each with position and image index)
trashes = []

# Player 1 (Blue - WASD)
snake1 = {
    "body": [[START_X1, START_Y1 + 2], [START_X1, START_Y1 + 1], [START_X1, START_Y1]],
    "direction": 0,
    "score": 0
}

# Player 2 (Red - Arrow Keys)
snake2 = {
    "body": [[START_X2, START_Y2 + 2], [START_X2, START_Y2 + 1], [START_X2, START_Y2]],
    "direction": 0,
    "score": 0
}

startFlag = False
gameoverFlag = False
speed = SPEED
score_text_ids = {"p1": None, "p2": None}
in_start_menu = True  # New flag for start menu state

# --- 3. Tkinter Initialization ---
root = tk.Tk()
root.title(WINDOW_TITLE)
root.resizable(False, False)

canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=BG_COLOR)
canvas.pack()
canvas.focus_set()

# Store button references for event binding
start_button_id = None
menu_button_id = None


# --- 4. Game Core Functions ---
def show_start_menu():
    """Display the start menu with game rules and start button"""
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

    # Rules Box - 调整高度，为按钮留出空间
    rules_box = canvas.create_rectangle(
        WIDTH // 2 - 250, 180,
        WIDTH // 2 + 250, 420,  # 高度从400调整到420
        fill="#446644", outline="#88CC88", width=3
    )

    # Rules Text - 调整行间距和位置
    rules = [
        "🎮 GAME RULES 🎮",
        "",
        "• Two snakes compete to clean up trash in the environment",
        "• Eat trash to grow longer and earn points",
        "• Avoid walls, yourself, and the other snake",
        "• Game ends when any snake crashes",
        "",
        "🎯 CONTROLS 🎯",
        "• BLUE SNAKE (Player 1): WASD Keys",
        "• RED SNAKE (Player 2): Arrow Keys",
        "",
        "🏆 WINNING 🏆",
        "• Player with highest score when game ends wins!"
    ]

    for i, line in enumerate(rules):
        color = "#FFFFFF" if "🎮" not in line and "🎯" not in line and "🏆" not in line else "#FFD700"
        font_size = 13 if "🎮" not in line and "🎯" not in line and "🏆" not in line else 15  # 稍微减小字体
        font_weight = "normal" if "🎮" not in line and "🎯" not in line and "🏆" not in line else "bold"

        canvas.create_text(
            WIDTH // 2, 200 + i * 18,  # 行间距从20调整到18
            text=line,
            fill=color,
            font=("Arial", font_size, font_weight),
            justify=tk.CENTER
        )

    # Start Button - 调整位置到规则框下方
    start_button_id = canvas.create_rectangle(
        WIDTH // 2 - 80, 450,  # Y坐标从430调整到450
        WIDTH // 2 + 80, 500,  # Y坐标从480调整到500
        fill="#44AA44", outline="#88CC88", width=2,
        tags="start_button"
    )

    canvas.create_text(
        WIDTH // 2, 475,  # Y坐标从455调整到475
        text="START GAME",
        fill="#FFFFFF",
        font=("Arial", 18, "bold"),
        tags="start_button_text"
    )

    # Bind click event to start button
    canvas.tag_bind("start_button", "<Button-1>", start_game_from_menu)
    canvas.tag_bind("start_button_text", "<Button-1>", start_game_from_menu)
    canvas.tag_bind("start_button", "<Enter>", lambda e: canvas.itemconfig(start_button_id, fill="#55BB55"))
    canvas.tag_bind("start_button", "<Leave>", lambda e: canvas.itemconfig(start_button_id, fill="#44AA44"))


def start_game_from_menu(event=None):
    """Start the game from the menu"""
    global in_start_menu, startFlag
    print("Starting game from menu...")  # Debug print
    in_start_menu = False
    startFlag = True

    # Initial direction (prevent snakes from being stationary)
    snake1["direction"] = KEY_A  # Blue starts moving left (A)
    snake2["direction"] = KEY_LEFT  # Red starts moving left (Arrow Left)

    canvas.delete("all")
    # Initialize game properly
    initialize_game()
    update()


def initialize_game():
    """Initialize the game state for a new game"""
    global trashes, speed, gameoverFlag, startFlag
    # Clear old trash
    trashes = []
    # Generate initial trash (fill up to MAX_TRASH_COUNT items)
    fillTrashesToMax()
    # Reset Player 1 (Blue - WASD)
    snake1["body"] = [[START_X1, START_Y1 + 2], [START_X1, START_Y1 + 1], [START_X1, START_Y1]]
    snake1["direction"] = KEY_A
    snake1["score"] = 0
    # Reset Player 2 (Red - Arrow Keys)
    snake2["body"] = [[START_X2, START_Y2 + 2], [START_X2, START_Y2 + 1], [START_X2, START_Y2]]
    snake2["direction"] = KEY_LEFT
    snake2["score"] = 0
    # Reset speed and states
    speed = SPEED
    gameoverFlag = False

    # Draw initial elements immediately
    drawSnake(snake1["body"], SNAKE1_COLOR, SNAKE1_HEAD_COLOR, SNAKE1_PATTERN_COLOR)
    drawSnake(snake2["body"], SNAKE2_COLOR, SNAKE2_HEAD_COLOR, SNAKE2_PATTERN_COLOR)
    drawAllTrashes()
    updateScores()


def drawBlock(item, color, outline_color=None, pattern=False, pattern_color=None):
    """Draw block (snake body/cover snake tail) with enhanced styling"""
    x = item[0] * BLOCK_SIZE
    y = item[1] * BLOCK_SIZE

    # Main body
    block_id = canvas.create_rectangle(
        x, y, x + BLOCK_SIZE, y + BLOCK_SIZE,
        fill=color, outline=outline_color or color, width=2
    )

    # Add pattern for visual appeal (alternating pattern for snake body)
    if pattern and pattern_color:
        # Draw small circles as pattern
        pattern_margin = BLOCK_SIZE // 4
        canvas.create_oval(
            x + pattern_margin, y + pattern_margin,
            x + BLOCK_SIZE - pattern_margin, y + BLOCK_SIZE - pattern_margin,
            fill=pattern_color, outline=""
        )


def drawSnakeHead(item, head_color, outline_color):
    """Draw a specially styled snake head"""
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
    """Draw complete snake with enhanced visuals"""
    for i, item in enumerate(snake_body):
        if i == 0:
            # Draw special head
            drawSnakeHead(item, head_color, snake_color)
        else:
            # Draw body with pattern (alternating pattern for visual interest)
            pattern = (i % 2 == 0)  # Every other segment gets pattern
            drawBlock(item, snake_color, snake_color, pattern, pattern_color)


def drawTrash(trash_info):
    """Draw single trash image"""
    x, y = trash_info["position"]
    img_x = x * BLOCK_SIZE
    img_y = y * BLOCK_SIZE
    img = trash_images[trash_info["image_index"]]
    # Add unique ID to trash image for easy deletion later
    trash_id = canvas.create_image(img_x, img_y, anchor=tk.NW, image=img)
    trash_info["id"] = trash_id  # Store canvas ID for trash


def drawAllTrashes():
    """Draw all trash items (delete before redrawing on refresh)"""
    # Delete all previous trash first
    for trash in trashes:
        if "id" in trash and trash["id"]:
            canvas.delete(trash["id"])
    # Draw all new trash
    for trash in trashes:
        drawTrash(trash)


def updateScores():
    """Update and display both players' scores"""
    # Delete old scores
    if score_text_ids["p1"]:
        canvas.delete(score_text_ids["p1"])
    if score_text_ids["p2"]:
        canvas.delete(score_text_ids["p2"])
    # Draw new scores
    score_text_ids["p1"] = canvas.create_text(
        80, 20, fill=SNAKE1_COLOR, font=("Arial", 18, "bold"),
        text=f"Player 1: {snake1['score']}"
    )
    score_text_ids["p2"] = canvas.create_text(
        WIDTH - 80, 20, fill=SNAKE2_COLOR, font=("Arial", 18, "bold"),
        text=f"Player 2: {snake2['score']}"
    )


def generateSingleTrash():
    """Generate new trash (ensure not on snake bodies)"""
    while True:
        # Random position and image
        new_trash_pos = [rand.randint(0, MAP_WIDTH - 1), rand.randint(0, MAP_HEIGHT - 1)]
        # Check if position is on either snake (avoid trash spawning on snakes)
        if new_trash_pos not in snake1["body"] and new_trash_pos not in snake2["body"]:
            return {
                "position": new_trash_pos,
                "image_index": rand.randint(0, len(trash_images) - 1),
                "id": None  # Canvas ID assigned during drawing
            }


def fillTrashesToMax():
    """Replenish trash to ensure MAX_TRASH_COUNT items on map"""
    current_trash_count = len(trashes)
    if current_trash_count < MAX_TRASH_COUNT:
        # Number of trash items needed
        need_count = MAX_TRASH_COUNT - current_trash_count
        for _ in range(need_count):
            trashes.append(generateSingleTrash())


def checkTrashCollision(head, snake):
    """Check if snake head eats trash, add points and refresh trash if so"""
    global trashes
    for i, trash in enumerate(trashes):
        if head == trash["position"]:
            # 1. Snake gains +1 point
            snake["score"] += 1
            # 2. Delete eaten trash
            if "id" in trash and trash["id"]:
                canvas.delete(trash["id"])
            del trashes[i]
            # 3. Immediately add new trash
            trashes.append(generateSingleTrash())
            # 4. Snake grows longer
            snake["body"].append(snake["body"][-1][:])
            # 5. Increase game speed (difficulty increase)
            global speed
            if speed > 60:
                speed -= 2
            return True  # Ate trash
    return False  # Didn't eat


def gameUpdate():
    """Update game state (both snakes + multiple trash items)"""
    # --- Update Player 1 (Blue - WASD) ---
    # Remove tail (cover with background color)
    tail1 = snake1["body"].pop()
    drawBlock(tail1, color=BG_COLOR)
    # Calculate new head
    head1 = [snake1["body"][0][0], snake1["body"][0][1]]
    snake1["body"].insert(0, head1)
    # Move head
    if snake1["direction"] == KEY_A:  # A left
        head1[0] -= 1
    elif snake1["direction"] == KEY_W:  # W up
        head1[1] -= 1
    elif snake1["direction"] == KEY_D:  # D right
        head1[0] += 1
    elif snake1["direction"] == KEY_S:  # S down
        head1[1] += 1
    # Draw Player 1
    drawSnake(snake1["body"], SNAKE1_COLOR, SNAKE1_HEAD_COLOR, SNAKE1_PATTERN_COLOR)

    # --- Update Player 2 (Red - Arrow Keys) ---
    tail2 = snake2["body"].pop()
    drawBlock(tail2, color=BG_COLOR)
    head2 = [snake2["body"][0][0], snake2["body"][0][1]]
    snake2["body"].insert(0, head2)
    if snake2["direction"] == KEY_LEFT:
        head2[0] -= 1
    elif snake2["direction"] == KEY_UP:
        head2[1] -= 1
    elif snake2["direction"] == KEY_RIGHT:
        head2[0] += 1
    elif snake2["direction"] == KEY_DOWN:
        head2[1] += 1
    drawSnake(snake2["body"], SNAKE2_COLOR, SNAKE2_HEAD_COLOR, SNAKE2_PATTERN_COLOR)

    # --- Check trash collisions + refresh trash ---
    checkTrashCollision(head1, snake1)
    checkTrashCollision(head2, snake2)
    # Draw all trash (delete before drawing to avoid overlap)
    drawAllTrashes()
    # Update scores
    updateScores()

    return head1, head2


def checkCollision(head, body, other_body):
    """Check collisions (wall/self/opponent)"""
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
        head1, head2 = gameUpdate()
        # Check if either player collides (game over)
        if checkCollision(head1, snake1["body"], snake2["body"]) or checkCollision(head2, snake2["body"],
                                                                                   snake1["body"]):
            gameoverFlag = True
        # Refresh game with new speed
        root.after(speed, update)
    elif gameoverFlag:
        overUpdate()


def move(event):
    """Handle keyboard input (dual player control) - SWAPPED CONTROLS"""
    global startFlag, gameoverFlag, in_start_menu

    # If in start menu, any key can start the game
    if in_start_menu:
        start_game_from_menu()
        return

    # Start/restart game from game over screen
    if not startFlag and gameoverFlag:
        if event.keycode:  # Any key restarts
            start_game_from_menu()
        return

    # Player 1 (Blue): WASD control (no U-turns)
    if event.keycode in [KEY_W, KEY_A, KEY_S, KEY_D]:
        if not ((snake1["direction"] == KEY_A and event.keycode == KEY_D) or
                (snake1["direction"] == KEY_W and event.keycode == KEY_S) or
                (snake1["direction"] == KEY_D and event.keycode == KEY_A) or
                (snake1["direction"] == KEY_S and event.keycode == KEY_W)):
            snake1["direction"] = event.keycode

    # Player 2 (Red): Arrow Keys control (no U-turns)
    if event.keycode in [KEY_LEFT, KEY_UP, KEY_RIGHT, KEY_DOWN]:
        if not ((snake2["direction"] == KEY_LEFT and event.keycode == KEY_RIGHT) or
                (snake2["direction"] == KEY_UP and event.keycode == KEY_DOWN) or
                (snake2["direction"] == KEY_RIGHT and event.keycode == KEY_LEFT) or
                (snake2["direction"] == KEY_DOWN and event.keycode == KEY_UP)):
            snake2["direction"] = event.keycode


def overUpdate():
    """Game over screen (show winner and final score)"""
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
    # Draw game over text
    canvas.create_text(x, y - 30, fill=winner_color, font=("Arial", 32, "bold"), text=winner_text)
    canvas.create_text(x, y + 20, fill="#FFFFFF", font=("Arial", 24),
                       text=f"Final Score: {snake1['score']} VS {snake2['score']}")
    canvas.create_text(x, y + 60, fill="#FF0000", font=("Arial", 20), text=GAMEOVER_TEXT)

    # Add "Back to Menu" button
    menu_button_id = canvas.create_rectangle(
        x - 100, y + 100,
        x + 100, y + 140,
        fill="#446644", outline="#88CC88", width=2,
        tags="menu_button"
    )
    canvas.create_text(
        x, y + 120,
        text="Back to Menu",
        fill="#FFFFFF",
        font=("Arial", 14, "bold"),
        tags="menu_button_text"
    )

    # Bind click event to menu button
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


    # Fallback: use colored squares instead of trash images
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
# Show start menu instead of initializing game directly
show_start_menu()
canvas.bind("<Key>", move)
root.mainloop()