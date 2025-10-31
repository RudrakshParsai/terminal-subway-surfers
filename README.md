# Terminal Train Dodger

A fast-paced, "infinite runner" style game that runs entirely in your terminal!
Dodge trains, avoid barriers, and collect coins to get the highest score.

This project was built from a simple prototype and expanded to include multiple
new gameplay mechanics, power-ups, and meta-features.

## Features

* Classic 3-lane infinite runner gameplay.
* Dynamic speed increase: The game gets faster over time!
* High Score System: Your best score is saved locally in `train_game_highscore.txt`.
* Colorful UI: Uses terminal colors for clear visuals.
* Scrolling Scenery: Background elements (`.` and `*`) move to enhance the sense of speed.
* Dashed Lane Lines: Lane markers scroll by, adding to the game's dynamism.

## Gameplay Elements

* `[O]` **Player**: That's you!
* `[^]` **Player (Jumping)**: You while jumping.
* `[$]` **Coin**: Collect these to increase your score by 10 points.
* `[█]` **Train**: A long obstacle. Hitting this will end the game.
* `[=]` **Barrier**: A short, 1-row obstacle. You must jump over it.

## Power-ups

* `[S]` **Shield**: Grants temporary invincibility from ALL obstacles.
* `[M]` **Magnet**: Automatically collects coins from adjacent lanes for a short time.
* `[T]` **Slow-Mo**: Resets the game speed back to the starting speed.

## How to Play (Controls)

* **Left Arrow**: Move one lane to the left.
* **Right Arrow**: Move one lane to the right.
* **Up Arrow**: Jump (lasts for a short duration).
* **'q'**: Quit the game at any time.
* **'r'**: Restart the game (from the game over screen).

## Requirements

* Python 3
* `curses` library (standard on Linux/macOS)
* `windows-curses` (if on Windows)

## How to Run

1.  Clone this repository.
2.  (If on Windows) Install the required dependency:
    ```sh
    pip install -r requirements.txt
    ```
3.  Run the game:
    ```sh
    python train_game.py
    ```