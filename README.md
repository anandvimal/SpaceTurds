# SpaceTurds
just a funny script. you will laugh if you run this.

Now fully gamified, competitive, and deeply unhinged. Ugly aliens are pooping on the planet. Shoot the turds before they land, and shoot the aliens before they drop more.

## Run it
```
pip install pygame
python3 game.py
```

## Controls
| Action | Input |
| --- | --- |
| Move | Mouse, arrow keys, or A/D |
| Fire | Hold left click or SPACE |
| Pause | P or ESC (Q while paused bails out) |
| Mute | M |
| Copy your brag line (game-over screen) | C |

## Compete
- **Classic leaderboard.** A top-10 all-time board. Make the cut and you enter your name. It starts stocked with CPU rivals (Plunger Pete holds #1 with 45,000), so there's always someone to chase.
- **Daily Challenge** (press **D** on the menu). Everyone gets the same seeded waves and aliens today, plus a daily rule twist such as *Glass Cannon* (one life, score x2), *Burrito Night* (aliens poop twice as fast) or *Cold Turkey* (no power-ups). It has its own daily board and keeps a streak of consecutive days played.
- **Live rival tracker.** The HUD shows your board position and the next score to beat. When you pass someone, the game announces it and your ship trash-talks them.
- **Brag line.** On the game-over screen, press **C** to copy a one-line summary of your run to the clipboard, ready to paste in a group chat.

## What's in it
- **Ugly aliens.** They fly across the top, strain until they turn red and sweaty, then drop turds. Splat one early for a bonus for every turd it never got to drop.
- **Boss waves.** Every 5th wave a crowned alien boss shows up (Queen Blorpa, Lord Stinkulon, The Colon-el...) and drops mega turds.
- **Turd types:**
  - Normal
  - Stinky: fast and zig-zags
  - Armored: wears a helmet, takes 3 hits
  - Golden: wears sunglasses, always drops a power-up
  - Mega: wears a crown, takes 8 hits
- **A ship that talks.** Your ship comments on everything, clean but unhinged: *"SON OF A BISCUIT!"*, *"WHY IS IT WARM?!"*, *"TELL MY TOASTER I LOVE IT"*.
- **Combos and multipliers.** Chain kills to build a multiplier up to **x8**, with shouts like *DOUBLE DOO!* and *TURDINATOR!*
- **Power-ups:**
  - Spread Shot
  - Rapid Fire
  - Shield
  - Slow-Mo
  - Nuke
  - Extra Life
- **Ranks and XP.** Every point counts toward lifetime XP. Ranks climb from *Toilet Trainee* to *Supreme Poobah*.
- **21 achievements.** Press **A** on the menu to see them.
- **New sprites.** All the turd, alien, power-up, plasma and nebula art in `sprites.py` is drawn in code, so there are no extra image files.

Your progress and both leaderboards are saved locally in `spaceturds_save.json`.
