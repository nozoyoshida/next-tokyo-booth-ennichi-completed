# E2E Test Infrastructure

This document outlines the design, architecture, and constraints of the End-to-End (E2E) testing suite for **AGENT ARCADE**.

## 1. Test Architecture & Framework

The E2E test suite is built on:
- **Framework**: `pytest` (version >= 9.1.0)
- **Driver**: `pytest-playwright` (version >= 0.8.0)
- **Target Browser**: Chromium (Google Chrome)

### System & Security Constraints
- The testing environment operates under **Santa Lockdown mode** on macOS.
- Ad-hoc signed and unapproved binaries (such as Homebrew-installed Node.js, Firefox, and WebKit within Playwright Caches) are blocked (terminated with SIGKILL / exit code 137).
- Therefore, the test suite must run using **Python 3 + pytest-playwright** on **Chromium** (which is signed and permitted).

## 2. Test Interface Contract

To facilitate opaque-box testing without knowledge of the internal rendering loop of each game, all games must implement the following DOM interface elements in their respective `index.html`:

| Element | Test ID / Selector | Expected Behavior |
|---|---|---|
| Main game viewport | `data-testid="game-canvas"` (or `canvas`, `#game-canvas`) | Must be present and visible during active gameplay. |
| Score display | `data-testid="score"` (or `#score`, `.score`) | Must contain the current numerical score. Starts at `0`. Increases as points are scored. |
| Game Over screen | `data-testid="game-over"` (or `#game-over`, `.game-over`) | Must not be visible/present during play. Becomes visible on game-over condition. |
| Retry instruction | `data-testid="retry-instruction"` (or `#retry-instruction`, `.retry`) | Text element containing instructions to press "R" to restart the game. |

### Controls Contract
- **Gameplay movement controls**: Games must be fully playable via keyboard as described on screen.
- **Reset/Retry Control**: When the Game Over screen is active, pressing the `KeyR` or `r`/`R` key must restart the game, resetting the score to `0` and hiding the Game Over screen.

## 3. Test Coverage Strategy (4 Tiers)

Each game has E2E test coverage across four tiers:

### Tier 1: Feature Coverage (>=5 cases per game)
- Initial state verification (iframe loads, canvas visible, score starts at 0, no errors).
- Basic movement and interaction (simulating movement keys, checking canvas response).
- Score accumulation (triggering scoring event, verifying score text updates).
- Game over transition (triggering death condition, verifying Game Over screen display).
- Retry / Reset flow (pressing 'R' at game over, verifying restart and score reset).

### Tier 2: Boundary & Corner Cases (>=5 cases per game)
- Rapid keyboard interactions (excessive inputs within short durations).
- Window focus / blur transitions (clicking outside and back into the iframe).
- Invalid keyboard inputs (pressing keys unrelated to controls).
- High score display formatting (ensuring score doesn't overlap UI at larger values).
- Simultaneous key presses (pressing conflicting movement keys).

### Tier 3: Cross-Feature Combinations
- Simulating rapid movement leading directly into a Game Over transition.
- Buffer-clearing verification (ensuring movement keys pressed during Game Over are not processed after retry).
- Zero console-error tolerance across the load -> play -> game-over -> retry cycle.

### Tier 4: Real-World Scenarios (Multi-step play sessions)
- Fully simulated play scenarios (e.g. Flappy Bird flying through a pipe, Pong paddle tracking the ball for a return rally, Snake taking multiple turns to collect food, Minesweeper flagged cells, Breakout bricks destroyed).

## 4. Console Error Monitoring

The test suite runs with strict console log inspection. The `conftest.py` fixture configures Playwright's page lifecycle to catch any uncaught exceptions or console errors:
- Any `console.error` call or uncaught page exception triggers a test failure.
- This ensures absolute stability and high-quality game code.
