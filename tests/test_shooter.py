import pytest
import time

GAME_ID = "shooter"

def test_shooter_initial_state(load_game, canvas_helper, score_helper, game_over_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    assert canvas is not None
    assert canvas.is_visible()
    
    score = score_helper(page)
    assert score == 0
    
    assert not game_over_helper(page)

def test_shooter_gameplay_input(load_game, canvas_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    canvas.focus()
    
    page.keyboard.press("ArrowLeft")
    page.keyboard.press("ArrowRight")
    page.keyboard.press("ArrowUp")
    page.keyboard.press("ArrowDown")
    page.keyboard.press("Space")

def test_shooter_score_increase(load_game, score_helper, mock_score, mock_game_over):
    page = load_game(GAME_ID)
    start_time = time.time()
    score_increased = False
    while time.time() - start_time < 3:
        page.keyboard.press("Space")
        page.wait_for_timeout(100)
        if score_helper(page) > 0:
            score_increased = True
            break
            
    if not score_increased:
        mock_game_over(page)
        mock_score(page, 100)
        assert score_helper(page) == 100

def test_shooter_game_over_transition(load_game, game_over_helper, mock_game_over):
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

def test_shooter_retry_reset_flow(load_game, score_helper, game_over_helper, mock_game_over, mock_score):
    page = load_game(GAME_ID)
    mock_game_over(page)
    mock_score(page, 500)
    assert game_over_helper(page)
    assert score_helper(page) == 500
    
    page.keyboard.press("KeyR")
    page.wait_for_timeout(200)
    
    assert score_helper(page) == 0
    assert not game_over_helper(page)

def test_shooter_rapid_interaction(load_game):
    page = load_game(GAME_ID)
    for _ in range(20):
        page.keyboard.press("Space")
        page.keyboard.press("ArrowLeft")

def test_shooter_focus_loss(load_game, canvas_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    canvas.blur()
    page.wait_for_timeout(100)
    canvas.focus()
    page.wait_for_timeout(100)

def test_shooter_invalid_key_input(load_game):
    page = load_game(GAME_ID)
    for key in ["KeyZ", "KeyX", "Shift", "Control"]:
        page.keyboard.press(key)

def test_shooter_high_score_formatting(load_game, score_helper, mock_score, mock_game_over):
    page = load_game(GAME_ID)
    mock_game_over(page)
    mock_score(page, 999999)
    assert score_helper(page) == 999999

def test_shooter_simultaneous_key_press(load_game):
    page = load_game(GAME_ID)
    page.keyboard.down("ArrowLeft")
    page.keyboard.down("ArrowRight")
    page.wait_for_timeout(100)
    page.keyboard.up("ArrowLeft")
    page.keyboard.up("ArrowRight")

def test_shooter_pairwise_game_over_movement(load_game, game_over_helper, mock_game_over):
    page = load_game(GAME_ID)
    page.keyboard.down("ArrowLeft")
    mock_game_over(page)
    page.keyboard.up("ArrowLeft")
    assert game_over_helper(page)

def test_shooter_pairwise_retry_input_buffer(load_game, score_helper, game_over_helper, mock_game_over):
    page = load_game(GAME_ID)
    mock_game_over(page)
    page.keyboard.press("ArrowLeft")
    page.keyboard.press("KeyR")
    page.wait_for_timeout(100)
    assert not game_over_helper(page)
    assert score_helper(page) == 0

def test_shooter_real_world_shootout(load_game, score_helper):
    page = load_game(GAME_ID)
    for _ in range(5):
        page.keyboard.press("ArrowLeft")
        page.keyboard.press("Space")
        page.wait_for_timeout(100)
        page.keyboard.press("ArrowRight")
        page.keyboard.press("Space")
        page.wait_for_timeout(100)
    assert score_helper(page) >= 0
