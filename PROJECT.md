# Project: AGENT ARCADE

## Architecture
- Lobby: `index.html` loads games using `<iframe>` previews.
- Configuration: `games.json` defines all 12 games and their metadata.
- Game Directories: Each game is self-contained in `games/<id>/` and must implement:
  - `games/<id>/index.html` (the game entry point)
  - `games/<id>/status.json` (progress report file)
  - Title art (Nano Banana or Canvas)
  - Keyboard controls, score, game over, retry (R key)
  - Playable without external assets/libs.

## Milestones
| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| M1 | E2E Testing Track | Create the E2E testing framework & tests for all 12 games | None | DONE |
| M2 | Group A Games | Implement and verify pong, snake, breakout, memory | None | DONE |
| M3 | Group B Games | Implement and verify 2048, minesweeper, flappy, tetris | None | DONE |
| M4 | Group C Games | Implement and verify shooter, maze3d, bugsmash, taiko | None | DONE |
| M5 | E2E Pass & Hardening | Pass 100% E2E tests and perform coverage hardening | M1, M2, M3, M4 | IN_PROGRESS (ID: 836c98bb-ecb9-4d6e-897a-de31c5af8540) |

## Code Layout
- Lobby: `index.html`
- Config: `games.json`
- Game files: `games/<id>/index.html`
- Game status: `games/<id>/status.json`
- Game reports: `games/<id>/report.md`
- Game screenshots: `games/<id>/screenshot.png`
- Agent metadata: `.agents/`
