# TEST READY - End-to-End Test Execution

This document details the commands and checklists for running the E2E test suite for **AGENT ARCADE**.

## 1. Test Command

To run the entire test suite:
```bash
python3 -m pytest tests/
```

To run tests for a single game (e.g. Pong):
```bash
python3 -m pytest tests/test_pong.py
```

To run with verbose output:
```bash
python3 -m pytest -v tests/
```

*Note: Since the game HTML files are dynamically created by other agents during their respective milestones, running the tests before the games are implemented will result in expected `FileNotFoundError` (Setup errors) for those games. This confirms the tests are looking in the correct paths.*

## 2. Coverage Checklist

### Tiers Coverage
- [x] **Tier 1: Feature Coverage**
  - Initial State Verification
  - Gameplay & Input Interaction
  - Score Accumulation
  - Game Over Transition
  - Retry / Reset Flow
- [x] **Tier 2: Boundary & Corner Cases**
  - Rapid Interaction
  - Tab / Focus Loss (blur/focus)
  - Invalid Key Input
  - High Score Formatting
  - Simultaneous Key Press
- [x] **Tier 3: Cross-Feature Combinations**
  - Game Over during rapid movement
  - Retry during input buffer clearing
- [x] **Tier 4: Real-World Scenarios** (Multi-step play sessions)
  - [x] Pong Classic Rally
  - [x] Snake Long Run
  - [x] Breakout Bounce
  - [x] Minesweeper Sweep
  - [x] Flappy High Flying
  - [x] Tetris Drops
  - [x] Shooter Shootout
  - [x] Maze3D Navigation
  - [x] Bugsmash Clicking
  - [x] Taiko Rhythm Drumming

### Game Suite Verification
- [x] Pong (`tests/test_pong.py`)
- [x] Snake (`tests/test_snake.py`)
- [x] Breakout (`tests/test_breakout.py`)
- [x] Memory (`tests/test_memory.py`)
- [x] 2048 (`tests/test_2048.py`)
- [x] Minesweeper (`tests/test_minesweeper.py`)
- [x] Flappy (`tests/test_flappy.py`)
- [x] Tetris (`tests/test_tetris.py`)
- [x] Shooter (`tests/test_shooter.py`)
- [x] Maze3D (`tests/test_maze3d.py`)
- [x] Bugsmash (`tests/test_bugsmash.py`)
- [x] Taiko (`tests/test_taiko.py`)

### Infrastructure Integrity
- [x] Strict console error hook (fails test on any `console.error` or uncaught exception).
- [x] Headless Chromium execution configured.
- [x] Portable local file URL loading.
