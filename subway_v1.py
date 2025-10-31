import curses
import random
import time

LANES = 3
START_SPEED = 0.2
MIN_SPEED = 0.05
SPEEDUP_RATE = 0.0005
TRAIN_PROB = 0.08
COIN_PROB = 0.03
MIN_GAP = 6  # spacing between trains in the same lane


def main(stdscr):
    curses.curs_set(0)
    # stdscr.nodelay(True)
    stdscr.timeout(50)

    height, width = stdscr.getmaxyx()
    if height < 20 or width < 30:
        stdscr.addstr(0, 0, "Terminal too small! Resize and try again.")
        stdscr.refresh()
        time.sleep(2)
        return

    while True:
        if not run_game(stdscr, height, width):
            break


def run_game(stdscr, height, width):
    player_lane = 1
    score = 0
    coins_collected = 0
    speed = START_SPEED
    obstacles = []  # trains
    coins = []  # coins

    while True:
        stdscr.clear()

        # Input
        # try:
        key = stdscr.getch()
        # except:
        #     key = -1
        if key == curses.KEY_LEFT and player_lane > 0:
            player_lane -= 1
        elif key == curses.KEY_RIGHT and player_lane < LANES - 1:
            player_lane += 1
        elif key == ord("q"):
            return False

        # Spawn trains
        if random.random() < TRAIN_PROB:
            lane = random.randint(0, LANES - 1)
            if all(not (ob["lane"] == lane and ob["row"] < MIN_GAP) for ob in obstacles):
                train_length = random.randint(3, 6)
                obstacles.append({"lane": lane, "row": -train_length, "length": train_length})

        # Spawn coin patterns (if lane is clear)
        if random.random() < COIN_PROB:
            spawn_coin_pattern(coins, obstacles)

        # Move trains & coins
        for ob in obstacles:
            ob["row"] += 1
        for c in coins:
            c["row"] += 1

        # Clean up off-screen trains
        obstacles = [ob for ob in obstacles if ob["row"] < height]
        # Clean up coins below player row
        coins = [c for c in coins if c["row"] < height and c["row"] <= height - 1]

        # Draw lanes
        lane_width = width // LANES
        for lane in range(1, LANES):
            for row in range(height):
                stdscr.addch(row, lane * lane_width, "|")

        # Draw trains
        for ob in obstacles:
            for i in range(ob["length"]):
                r = ob["row"] + i
                if 0 <= r < height:
                    x = ob["lane"] * lane_width + lane_width // 2
                    stdscr.addch(r, x, "█")

        # Draw coins
        for c in coins:
            if 0 <= c["row"] < height:
                x = c["lane"] * lane_width + lane_width // 2
                stdscr.addch(c["row"], x, "$")

        # Draw player
        player_x = player_lane * lane_width + lane_width // 2
        player_y = height - 2
        stdscr.addch(player_y, player_x, "O")

        # Collision with trains
        for ob in obstacles:
            if ob["lane"] == player_lane and ob["row"] <= player_y < ob["row"] + ob["length"]:
                return game_over_screen(stdscr, height, width, score, coins_collected)

        # Collect coins (fairer: ±1 row tolerance)
        for c in coins[:]:
            if c["lane"] == player_lane and abs(c["row"] - player_y) <= 1:
                coins.remove(c)
                score += 10
                coins_collected += 1

        # Update score + speed
        score += 1
        speed = max(MIN_SPEED, speed - SPEEDUP_RATE)
        stdscr.addstr(0, 2, f"Score: {score}  Coins: {coins_collected}  Speed: {round(1/speed, 1)}")

        stdscr.refresh()
        time.sleep(speed)


def spawn_coin_pattern(coins, obstacles):
    """Spawn a random coin pattern if lane is clear."""
    pattern = random.choice(["line", "row", "zigzag"])
    lane = random.randint(0, LANES - 1)

    # Prevent coins spawning inside trains
    def lane_clear(l):
        return all(not (ob["lane"] == l and -6 <= ob["row"] <= 2) for ob in obstacles)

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
    msg = "🚂 CRASH! 🚂"
    score_msg = f"Final Score: {score}   Coins: {coins}"
    restart_msg = "Press R to restart or Q to quit."

    stdscr.addstr(height // 2, (width - len(msg)) // 2, msg)
    stdscr.addstr(height // 2 + 1, (width - len(score_msg)) // 2, score_msg)
    stdscr.addstr(height // 2 + 2, (width - len(restart_msg)) // 2, restart_msg)
    stdscr.refresh()

    while True:
        key = stdscr.getch()
        if key in [ord("q"), ord("Q")]:
            return False
        elif key in [ord("r"), ord("R")]:
            return True


if __name__ == "__main__":
    curses.wrapper(main)
