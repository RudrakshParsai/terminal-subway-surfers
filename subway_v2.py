import curses
import random
import time
import os

# --- Game Constants ---
LANES = 3
START_SPEED = 0.2
MIN_SPEED = 0.05
SPEEDUP_RATE = 0.0005
MIN_GAP = 6  # Spacing between trains in the same lane
HIGH_SCORE_FILE = "train_game_highscore.txt"

# --- Spawn Probabilities (per game tick) ---
TRAIN_PROB = 0.08
COIN_PROB = 0.03
BARRIER_PROB = 0.05
POWERUP_PROB = 0.01
SCENERY_PROB = 0.1

# --- Power-up Durations (in game ticks) ---
INVINCIBLE_DURATION = 100
MAGNET_DURATION = 150
JUMP_DURATION = 3

# --- Color Pair IDs ---
PLAYER_COLOR_ID = 1
TRAIN_COLOR_ID = 2
COIN_COLOR_ID = 3
LANE_COLOR_ID = 4
UI_COLOR_ID = 5
CRASH_COLOR_ID = 6
BARRIER_COLOR_ID = 7
SCENERY_COLOR_ID = 8
SHIELD_COLOR_ID = 9
POWERUP_S_COLOR_ID = 10 # Shield
POWERUP_M_COLOR_ID = 11 # Magnet
POWERUP_T_COLOR_ID = 12 # Time (Slow-Mo)

# --- Helper Functions for High Score ---

def load_high_score():
    """Loads the high score from the file."""
    if not os.path.exists(HIGH_SCORE_FILE):
        return 0
    try:
        with open(HIGH_SCORE_FILE, "r") as f:
            return int(f.read())
    except ValueError:
        return 0

def update_high_score(new_score):
    """Updates the high score file if the new score is higher."""
    current_high = load_high_score()
    if new_score > current_high:
        try:
            with open(HIGH_SCORE_FILE, "w") as f:
                f.write(str(new_score))
            return new_score
        except IOError:
            pass # Failed to write, but don't crash
    return current_high

# --- Main Game ---

def main(stdscr):
    curses.curs_set(0)
    stdscr.timeout(50)   # Set game tick rate (50ms)

    height, width = stdscr.getmaxyx()
    if height < 20 or width < 30:
        stdscr.addstr(0, 0, "Terminal too small! Resize and try again.")
        stdscr.refresh()
        time.sleep(2)
        return

    # --- Initialize Colors ---
    curses.start_color()
    curses.use_default_colors() 
    curses.init_pair(PLAYER_COLOR_ID, curses.COLOR_CYAN, -1)
    curses.init_pair(TRAIN_COLOR_ID, curses.COLOR_RED, -1)
    curses.init_pair(COIN_COLOR_ID, curses.COLOR_YELLOW, -1)
    curses.init_pair(LANE_COLOR_ID, curses.COLOR_WHITE, -1)
    curses.init_pair(UI_COLOR_ID, curses.COLOR_GREEN, -1)
    curses.init_pair(CRASH_COLOR_ID, curses.COLOR_RED, -1)
    curses.init_pair(BARRIER_COLOR_ID, curses.COLOR_MAGENTA, -1)
    curses.init_pair(SCENERY_COLOR_ID, curses.COLOR_BLUE, -1) # Faint color
    curses.init_pair(SHIELD_COLOR_ID, curses.COLOR_WHITE, -1) # Bright white
    curses.init_pair(POWERUP_S_COLOR_ID, curses.COLOR_WHITE, -1)
    curses.init_pair(POWERUP_M_COLOR_ID, curses.COLOR_BLUE, -1)
    curses.init_pair(POWERUP_T_COLOR_ID, curses.COLOR_GREEN, -1)
    # -------------------------
    
    high_score = load_high_score()

    while True:
        # Pass high_score to run_game, get new high_score back
        result, score = run_game(stdscr, height, width, high_score)
        high_score = update_high_score(score) # Update file
        
        if not result: # result is False if user quits
            break


def run_game(stdscr, height, width, high_score):
    player_lane = 1
    score = 0
    coins_collected = 0
    speed = START_SPEED
    
    # --- Entity Lists ---
    obstacles = []  # trains
    coins = []
    barriers = []
    powerups = []
    scenery = []
    
    # --- Player State ---
    is_invincible = False
    invincible_timer = 0
    magnet_timer = 0
    is_jumping = False
    jump_timer = 0

    # --- Get Color Pairs ---
    PLAYER_COLOR = curses.color_pair(PLAYER_COLOR_ID)
    TRAIN_COLOR = curses.color_pair(TRAIN_COLOR_ID)
    COIN_COLOR = curses.color_pair(COIN_COLOR_ID)
    LANE_COLOR = curses.color_pair(LANE_COLOR_ID)
    UI_COLOR = curses.color_pair(UI_COLOR_ID)
    BARRIER_COLOR = curses.color_pair(BARRIER_COLOR_ID)
    SCENERY_COLOR = curses.color_pair(SCENERY_COLOR_ID) | curses.A_DIM
    SHIELD_COLOR = curses.color_pair(SHIELD_COLOR_ID) | curses.A_BOLD
    POWERUP_S_COLOR = curses.color_pair(POWERUP_S_COLOR_ID) | curses.A_BOLD
    POWERUP_M_COLOR = curses.color_pair(POWERUP_M_COLOR_ID) | curses.A_BOLD
    POWERUP_T_COLOR = curses.color_pair(POWERUP_T_COLOR_ID) | curses.A_BOLD
    
    lane_width = width // LANES

    while True:
        stdscr.clear()

        # --- Input ---
        key = stdscr.getch()
        
        if key == curses.KEY_LEFT and player_lane > 0:
            player_lane -= 1
        elif key == curses.KEY_RIGHT and player_lane < LANES - 1:
            player_lane += 1
        elif key == curses.KEY_UP and not is_jumping:
            is_jumping = True
            jump_timer = JUMP_DURATION
        elif key == ord("q"):
            return False, score # Quit

        # --- Update Timers ---
        if invincible_timer > 0:
            invincible_timer -= 1
            if invincible_timer == 0:
                is_invincible = False
        
        if magnet_timer > 0:
            magnet_timer -= 1

        if jump_timer > 0:
            jump_timer -= 1
            if jump_timer == 0:
                is_jumping = False

        # --- Spawning Logic ---
        # (Lane clearing checks prevent overlapping spawns)
        def is_lane_clear(l, r_start, r_end):
             # Check all entities
             for ob in obstacles:
                 if ob["lane"] == l and (ob["row"] <= r_end and ob["row"] + ob["length"] >= r_start):
                     return False
             for b in barriers:
                 if b["lane"] == l and r_start <= b["row"] <= r_end:
                     return False
             return True

        # Spawn trains
        if random.random() < TRAIN_PROB:
            lane = random.randint(0, LANES - 1)
            if all(not (ob["lane"] == lane and ob["row"] < MIN_GAP) for ob in obstacles):
                train_length = random.randint(3, 6)
                obstacles.append({"lane": lane, "row": -train_length, "length": train_length})

        # Spawn barriers
        if random.random() < BARRIER_PROB:
            lane = random.randint(0, LANES - 1)
            if is_lane_clear(lane, -2, 2):
                barriers.append({"lane": lane, "row": -1})
        
        # Spawn coin patterns
        if random.random() < COIN_PROB:
            spawn_coin_pattern(coins, obstacles, barriers)

        # Spawn powerups
        if random.random() < POWERUP_PROB:
            lane = random.randint(0, LANES - 1)
            if is_lane_clear(lane, -2, 2):
                ptype = random.choice(["S", "M", "T"])
                powerups.append({"lane": lane, "row": -1, "type": ptype})
        
        # Spawn scenery
        if random.random() < SCENERY_PROB:
            lane = random.randint(0, LANES - 1)
            # Spawn in-between lanes
            x_offset = random.choice([-lane_width // 4, lane_width // 4])
            char = random.choice([".", "*"])
            scenery.append({"lane": lane, "x_offset": x_offset, "row": -1, "char": char})


        # --- Move Entities ---
        for entity_list in [obstacles, coins, barriers, powerups, scenery]:
            for item in entity_list:
                item["row"] += 1

        # --- Clean Up Off-Screen Entities ---
        obstacles = [ob for ob in obstacles if ob["row"] < height]
        coins = [c for c in coins if c["row"] < height]
        barriers = [b for b in barriers if b["row"] < height]
        powerups = [p for p in powerups if p["row"] < height]
        scenery = [s for s in scenery if s["row"] < height]

        # --- Drawing ---
        
        # Draw lanes (dashed)
        for lane in range(1, LANES):
            for row in range(height):
                if (row + score) % 4 < 3: # Draw 3, skip 1
                    stdscr.addch(row, lane * lane_width, "|", LANE_COLOR | curses.A_DIM)

        # Draw scenery
        for s in scenery:
            if 0 <= s["row"] < height:
                x = s["lane"] * lane_width + lane_width // 2 + s["x_offset"]
                stdscr.addch(s["row"], x, s["char"], SCENERY_COLOR)

        # Draw trains
        for ob in obstacles:
            for i in range(ob["length"]):
                r = ob["row"] + i
                if 0 <= r < height:
                    x = ob["lane"] * lane_width + lane_width // 2
                    stdscr.addch(r, x, "█", TRAIN_COLOR)
        
        # Draw barriers
        for b in barriers:
            if 0 <= b["row"] < height:
                x = b["lane"] * lane_width + lane_width // 2
                stdscr.addch(b["row"], x, "=", BARRIER_COLOR)

        # Draw coins
        for c in coins:
            if 0 <= c["row"] < height:
                x = c["lane"] * lane_width + lane_width // 2
                stdscr.addch(c["row"], x, "$", COIN_COLOR)
        
        # Draw powerups
        for p in powerups:
            if 0 <= p["row"] < height:
                x = p["lane"] * lane_width + lane_width // 2
                color = POWERUP_S_COLOR
                if p["type"] == "M": color = POWERUP_M_COLOR
                elif p["type"] == "T": color = POWERUP_T_COLOR
                stdscr.addch(p["row"], x, p["type"], color)

        # Draw player
        player_x = player_lane * lane_width + lane_width // 2
        player_y = height - 3 if is_jumping else height - 2
        player_char = "^" if is_jumping else "O"
        player_color = SHIELD_COLOR if is_invincible else PLAYER_COLOR
        stdscr.addch(player_y, player_x, player_char, player_color)

        # --- Collisions & Collections ---
        
        # Collision with trains
        if not is_invincible:
            for ob in obstacles:
                if ob["lane"] == player_lane and ob["row"] <= player_y < ob["row"] + ob["length"]:
                    return game_over_screen(stdscr, height, width, score, coins_collected)
        
        # Collision with barriers
        if not is_invincible and not is_jumping:
            for b in barriers:
                if b["lane"] == player_lane and b["row"] == player_y:
                    return game_over_screen(stdscr, height, width, score, coins_collected)

        # Collect coins
        for c in coins[:]:
            is_close = abs(c["row"] - player_y) <= 1
            is_in_lane = c["lane"] == player_lane
            is_magnetized = magnet_timer > 0 and abs(c["lane"] - player_lane) == 1
            
            if is_close and (is_in_lane or is_magnetized):
                coins.remove(c)
                score += 10
                coins_collected += 1
        
        # Collect powerups
        for p in powerups[:]:
            if p["lane"] == player_lane and abs(p["row"] - player_y) <= 1:
                if p["type"] == "S":
                    is_invincible = True
                    invincible_timer = INVINCIBLE_DURATION
                elif p["type"] == "M":
                    magnet_timer = MAGNET_DURATION
                elif p["type"] == "T":
                    speed = START_SPEED
                powerups.remove(p)


        # --- Update Score & Speed ---
        score += 1
        speed = max(MIN_SPEED, speed - SPEEDUP_RATE)
        ui_string = f"Score: {score}  High Score: {high_score}  Coins: {coins_collected}"
        stdscr.addstr(0, 2, ui_string, UI_COLOR)
        # Debug timers
        # stdscr.addstr(1, 2, f"INV: {invincible_timer} MAG: {magnet_timer} JMP: {jump_timer}")

        stdscr.refresh()
        time.sleep(speed)


def spawn_coin_pattern(coins, obstacles, barriers):
    """Spawn a random coin pattern if lane is clear."""
    pattern = random.choice(["line", "row", "zigzag"])
    lane = random.randint(0, LANES - 1)

    # Prevent coins spawning inside obstacles
    def lane_clear(l):
        is_train = any(ob["lane"] == l and -6 <= ob["row"] <= 2 for ob in obstacles)
        is_barrier = any(b["lane"] == l and -6 <= b["row"] <= 2 for b in barriers)
        return not is_train and not is_barrier

    if pattern == "line":
        if lane_clear(lane):
            for i in range(5):
                coins.append({"lane": lane, "row": -(i + 1) * 2})

    elif pattern == "row":
        for l in range(LANES):
            if lane_clear(l):
                coins.append({"lane": l, "row": -1})

    elif pattern == "zigzag":
        start_lane = random.randint(0, LANES - 1)
        for i in range(6):
            l = (start_lane + i) % LANES
            if lane_clear(l):
                coins.append({"lane": l, "row": -(i + 1) * 2})


def game_over_screen(stdscr, height, width, score, coins):
    CRASH_COLOR = curses.color_pair(CRASH_COLOR_ID)
    UI_COLOR = curses.color_pair(UI_COLOR_ID)
    
    # Update high score file and get the definitive high score
    final_high_score = update_high_score(score)

    msg = "🚂 CRASH! 🚂"
    score_msg = f"Final Score: {score}   Coins: {coins}"
    high_score_msg = f"High Score: {final_high_score}"
    restart_msg = "Press R to restart or Q to quit."

    stdscr.addstr(height // 2 - 1, (width - len(msg)) // 2, msg, CRASH_COLOR | curses.A_BOLD)
    stdscr.addstr(height // 2 + 0, (width - len(score_msg)) // 2, score_msg, UI_COLOR)
    stdscr.addstr(height // 2 + 1, (width - len(high_score_msg)) // 2, high_score_msg, UI_COLOR)
    stdscr.addstr(height // 2 + 3, (width - len(restart_msg)) // 2, restart_msg)
    stdscr.refresh()

    stdscr.timeout(-1) # Wait indefinitely for a key press
    while True:
        key = stdscr.getch()
        if key in [ord("q"), ord("Q")]:
            stdscr.timeout(50) # Reset timeout for the game
            return False, score # Return (don't restart), and the score
        elif key in [ord("r"), ord("R")]:
            stdscr.timeout(50) # Reset timeout for the game
            return True, score # Return (do restart), and the score


if __name__ == "__main__":
    curses.wrapper(main)