import os
import pytest

@pytest.fixture
def workspace_root():
    """Returns the absolute path to the workspace root."""
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

@pytest.fixture
def page(page):
    """
    Overrides the default Playwright page fixture to listen for console errors
    and uncaught exceptions during the test lifecycle.
    Fails the test on teardown if any errors are detected.
    """
    console_errors = []

    def handle_console(msg):
        if msg.type == "error":
            # Filter out developer debug/logging messages that use console.error
            text = msg.text.strip()
            if text.startswith("DEBUG -") or text.startswith("DEBUG:") or "[DEBUG]" in text:
                return
            console_errors.append(f"Console Error: {msg.text} (Location: {msg.location})")

    def handle_pageerror(exc):
        console_errors.append(f"Uncaught Exception: {exc.message}\n{exc.stack}")

    page.on("console", handle_console)
    page.on("pageerror", handle_pageerror)

    yield page

    if console_errors:
        errors_str = "\n".join(console_errors)
        pytest.fail(f"Test failed due to console errors / uncaught exceptions:\n{errors_str}")

@pytest.fixture
def load_game(page, workspace_root):
    """
    Loads a game's index.html by its directory ID, and attempts to dismiss
    any initial overlays or Start/Title screens.
    """
    def _load(game_id):
        game_path = os.path.join(workspace_root, "games", game_id, "index.html")
        if not os.path.exists(game_path):
            raise FileNotFoundError(f"Game file not found at: {game_path}")
        file_url = f"file://{game_path}"
        page.goto(file_url)
        page.wait_for_load_state("load")
        
        # Focus the page body
        page.locator("body").focus()
        page.wait_for_timeout(200)

        # Proactively dismiss start overlays/screens by clicking them or pressing key
        try:
            start_selectors = [
                '#start-btn', '.press-start', '.start-prompt', 
                '#screen-title', '#title-overlay', '.overlay', '#start-screen'
            ]
            for sel in start_selectors:
                loc = page.locator(sel)
                if loc.count() > 0 and loc.first.is_visible():
                    loc.first.click()
                    page.wait_for_timeout(100)
        except Exception:
            pass

        # Send generic key presses to kick off "Press any key to start"
        try:
            page.keyboard.press("Space")
            page.wait_for_timeout(100)
            page.keyboard.press("Enter")
            page.wait_for_timeout(100)
        except Exception:
            pass

        return page
    return _load

@pytest.fixture
def score_helper():
    """Helper to retrieve numerical score from page (differentiating active vs game-over scores)."""
    def _get(page):
        # Active gameplay score elements (checked first, even if hidden/on canvas)
        active_selectors = [
            '[data-testid="score"]', '#score', '.score', 
            '#score-player', '.score-val', '#stat-score'
        ]
        for selector in active_selectors:
            try:
                locator = page.locator(selector)
                if locator.count() > 0:
                    text = locator.first.text_content().strip()
                    digits = "".join(c for c in text if c.isdigit())
                    if digits:
                        return int(digits)
            except Exception:
                continue

        # Game-over specific score elements (ONLY read if currently visible)
        game_over_selectors = ['#final-score', '#res-score', '#gameover-score']
        for selector in game_over_selectors:
            try:
                locator = page.locator(selector)
                if locator.count() > 0 and locator.first.is_visible():
                    text = locator.first.text_content().strip()
                    digits = "".join(c for c in text if c.isdigit())
                    if digits:
                        return int(digits)
            except Exception:
                continue

        # Fallback: check if the visible body has any text like "Score: X"
        try:
            body_text = page.locator("body").inner_text()
            import re
            match = re.search(r"score\s*:\s*(\d+)", body_text, re.IGNORECASE)
            if match:
                return int(match.group(1))
        except Exception:
            pass
        return 0
    return _get

@pytest.fixture
def game_over_helper():
    """Helper to detect if game-over is active/visible."""
    def _is_over(page):
        selectors = [
            '[data-testid="game-over"]', '#game-over', '.game-over',
            '#gameover-overlay', '#screen-gameover', '#gameover', '.gameover',
            '#game-over-screen', '#results-screen', '.results-screen'
        ]
        for selector in selectors:
            try:
                locator = page.locator(selector)
                if locator.count() > 0 and locator.first.is_visible():
                    return True
            except Exception:
                continue
        # Fallback: check if "game over" or "failed" or "clear" text is visible on screen
        try:
            body_text = page.locator("body").inner_text()
            lower_text = body_text.lower()
            if "game over" in lower_text or "system failure" in lower_text or "stage clear" in lower_text or "stage failed" in lower_text:
                return True
        except Exception:
            pass
        return False
    return _is_over

@pytest.fixture
def retry_instruction_helper():
    """Helper to retrieve retry instruction text."""
    def _get_text(page):
        selectors = [
            '[data-testid="retry-instruction"]', '#retry-instruction', '.retry',
            '[class*="retry"]', '[id*="retry"]'
        ]
        for selector in selectors:
            try:
                locator = page.locator(selector)
                if locator.count() > 0 and locator.first.is_visible():
                    return locator.first.inner_text().strip()
            except Exception:
                continue
        return ""
    return _get_text

@pytest.fixture
def canvas_helper():
    """Helper to locate the main game area / viewport / canvas."""
    def _get(page):
        selectors = [
            '[data-testid="game-canvas"]', 'canvas', '#game-canvas',
            '.grid-container', '.game-container', '#game-container',
            '#board', '.board', '.game-board', '#arcade-container'
        ]
        for selector in selectors:
            try:
                locator = page.locator(selector)
                if locator.count() > 0 and locator.first.is_visible():
                    return locator.first
            except Exception:
                continue
        return None
    return _get

@pytest.fixture
def mock_game_over():
    """Mocks/forces the game over screen to become visible and updates JS state if exposed."""
    def _mock(page):
        page.evaluate("""
            // Attempt to call global functions to naturally trigger state change
            if (typeof window.changeState === 'function') {
                window.changeState('GAMEOVER');
            } else if (typeof window.endGame === 'function') {
                window.endGame(false);
            } else if (typeof window.gameOver === 'function') {
                window.gameOver();
            } else if (typeof window.triggerGameOver === 'function') {
                window.triggerGameOver();
            } else if (window.game && typeof window.game.gameOver === 'function') {
                window.game.gameOver();
            } else if (window.game && typeof window.game.triggerGameOver === 'function') {
                window.game.triggerGameOver();
            }
            
            // Also attempt to set global state variables if exposed
            if (typeof window.gameState !== 'undefined') {
                window.gameState = 2; // Usually Game Over state index
            }
        """)
        # Fallback to UI toggle
        page.evaluate("""
            const selectors = [
                '[data-testid="game-over"]', '#game-over', '.game-over',
                '#gameover-overlay', '#screen-gameover', '#gameover', '.gameover',
                '#game-over-screen', '#results-screen', '.results-screen'
            ];
            selectors.forEach(sel => {
                const el = document.querySelector(sel);
                if (el) {
                    el.classList.remove('hidden');
                    el.classList.remove('hidden-screen');
                    el.classList.add('active');
                    
                    // Clear display: none inline if set, but don't force 'block'
                    if (el.style.display === 'none') {
                        el.style.display = '';
                    }
                    
                    // Ensure visibility
                    el.style.visibility = 'visible';
                    el.style.opacity = '1';
                }
            });
        """)
    return _mock

@pytest.fixture
def mock_score():
    """Mocks/forces the score and HUD display to update."""
    def _mock(page, val):
        page.evaluate(f"""
            const huds = ['#hud', '.hud', '#score-container', '.score-container'];
            huds.forEach(sel => {{
                const el = document.querySelector(sel);
                if (el) {{
                    el.classList.remove('hidden');
                    if (el.style.display === 'none') {{
                        el.style.display = '';
                    }}
                }}
            }});
            const scores = [
                '[data-testid="score"]', '#score', '.score', 
                '#score-player', '#gameover-score', '.score-val',
                '#final-score', '#res-score', '#stat-score'
            ];
            scores.forEach(sel => {{
                const el = document.querySelector(sel);
                if (el) {{
                    el.innerText = '{val}';
                    el.textContent = '{val}';
                }}
            }});
        """)
    return _mock
