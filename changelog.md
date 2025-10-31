# Changelog

## [v0.2.0] - Gameplay Overhaul

This release adds major new gameplay mechanics, meta-features, and visual polish to the game.

### ✨ Added Features

* **Power-ups:** Added three new collectible power-ups that spawn randomly:
    * `[S]` **Shield:** Grants temporary invincibility to all obstacles.
    * `[M]` **Magnet:** Automatically collects coins from adjacent lanes for a short time.
    * `[T]` **Slow-Mo:** Resets the game speed back to the `START_SPEED`.
* **Jump Mechanic:** Players can now press the `UP_ARROW` to jump.
* **New Obstacle:** Added single-row "Barriers" (`=`). These can be safely passed over by jumping.
* **High Score System:** The game now saves the high score to `train_game_highscore.txt`. The high score is displayed on the main UI and on the "Game Over" screen.

### 🎨 Visual Improvements

* **Scrolling Scenery:** Added faint `.` and `*` particles that scroll by between lanes to create a better sense of motion and atmosphere.
* **Dashed Lane Lines:** The static lane dividers (`|`) are now "dashed" and scroll downwards, enhancing the feeling of speed.
* **New Colors:** Added distinct colors for all new power-ups, barriers, and the player's "shielded" state.

---

## [v0.1.1] - Initial Refactor & Polish

This release focused on cleaning up the initial prototype, adding color, and improving the game loop.

### 🎨 Visual Improvements

* **Added Colors:** Implemented `curses.color_pair` to add initial colors for:
    * Player (`O`)
    * Trains (`█`)
    * Coins (`$`)
    * Lanes (`|`)
    * UI Text (Score, etc.)
    * "Game Over" message
