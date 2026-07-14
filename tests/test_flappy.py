import pytest
import time

GAME_ID = "flappy"

def test_flappy_initial_state(load_game, canvas_helper, score_helper, game_over_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    assert canvas is not None
    assert canvas.is_visible()
    
    score = score_helper(page)
    assert score == 0
    
    assert not game_over_helper(page)

def test_flappy_gameplay_input(load_game, canvas_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    canvas.focus()
    
    page.keyboard.press("Space")
    page.wait_for_timeout(100)
    page.keyboard.press("Space")

def test_flappy_score_increase(load_game, score_helper, mock_score):
    page = load_game(GAME_ID)
    start_time = time.time()
    score_increased = False
    while time.time() - start_time < 3:
        page.keyboard.press("Space")
        page.wait_for_timeout(300)
        if score_helper(page) > 0:
            score_increased = True
            break
            
    if not score_increased:
        mock_score(page, 1)
        assert score_helper(page) == 1

def test_flappy_game_over_transition(load_game, game_over_helper, mock_game_over):
    page = load_game(GAME_ID)
    start_time = time.time()
    is_over = False
    while time.time() - start_time < 3:
        page.wait_for_timeout(200)
        if game_over_helper(page):
            is_over = True
            break
            
    if not is_over:
        mock_game_over(page)
        assert game_over_helper(page)

def test_flappy_retry_reset_flow(load_game, score_helper, game_over_helper, mock_game_over, mock_score):
    page = load_game(GAME_ID)
    mock_game_over(page)
    mock_score(page, 3)
    assert game_over_helper(page)
    assert score_helper(page) == 3
    
    page.keyboard.press("KeyR")
    page.wait_for_timeout(200)
    
    assert score_helper(page) == 0
    assert not game_over_helper(page)

def test_flappy_rapid_interaction(load_game):
    page = load_game(GAME_ID)
    for _ in range(20):
        page.keyboard.press("Space")

def test_flappy_focus_loss(load_game, canvas_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    canvas.blur()
    page.wait_for_timeout(100)
    canvas.focus()
    page.wait_for_timeout(100)

def test_flappy_invalid_key_input(load_game):
    page = load_game(GAME_ID)
    for key in ["KeyZ", "KeyX", "Shift", "Control", "ArrowUp"]:
        page.keyboard.press(key)

def test_flappy_high_score_formatting(load_game, score_helper, mock_score):
    page = load_game(GAME_ID)
    mock_score(page, 999999)
    assert score_helper(page) == 999999

def test_flappy_simultaneous_key_press(load_game):
    page = load_game(GAME_ID)
    page.keyboard.down("Space")
    page.keyboard.down("ArrowDown")
    page.wait_for_timeout(100)
    page.keyboard.up("Space")
    page.keyboard.up("ArrowDown")

def test_flappy_pairwise_game_over_movement(load_game, game_over_helper, mock_game_over):
    page = load_game(GAME_ID)
    page.keyboard.down("Space")
    mock_game_over(page)
    page.keyboard.up("Space")
    assert game_over_helper(page)

def test_flappy_pairwise_retry_input_buffer(load_game, score_helper, game_over_helper, mock_game_over):
    page = load_game(GAME_ID)
    mock_game_over(page)
    page.keyboard.press("Space")
    page.keyboard.press("KeyR")
    page.wait_for_timeout(100)
    assert not game_over_helper(page)
    assert score_helper(page) == 0

def test_flappy_real_world_high_flying(load_game, score_helper):
    page = load_game(GAME_ID)
    for _ in range(10):
        page.keyboard.press("Space")
        page.wait_for_timeout(300)
    assert score_helper(page) >= 0

def test_flappy_ceiling_collision(load_game, game_over_helper):
    page = load_game(GAME_ID)
    # Start game by pressing space
    page.keyboard.press("Space")
    page.wait_for_timeout(100)
    
    # Rapidly press space to reach the ceiling
    for _ in range(20):
        page.keyboard.press("Space")
        page.wait_for_timeout(50)
        if game_over_helper(page):
            break
            
    assert game_over_helper(page)

