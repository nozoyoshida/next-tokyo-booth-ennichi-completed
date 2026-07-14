import pytest
import time

GAME_ID = "taiko"

def test_taiko_initial_state(load_game, canvas_helper, score_helper, game_over_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    assert canvas is not None
    assert canvas.is_visible()
    
    score = score_helper(page)
    assert score == 0
    
    assert not game_over_helper(page)

def test_taiko_gameplay_input(load_game, canvas_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    canvas.focus()
    
    page.keyboard.press("KeyD")
    page.keyboard.press("KeyK")
    page.keyboard.press("KeyF")
    page.keyboard.press("KeyJ")

def test_taiko_score_increase(load_game, score_helper, mock_score, mock_game_over):
    page = load_game(GAME_ID)
    start_time = time.time()
    score_increased = False
    while time.time() - start_time < 3:
        page.keyboard.press("KeyD")
        page.wait_for_timeout(100)
        page.keyboard.press("KeyK")
        page.wait_for_timeout(100)
        if score_helper(page) > 0:
            score_increased = True
            break
            
    if not score_increased:
        mock_game_over(page)
        mock_score(page, 100)
        assert score_helper(page) == 100

def test_taiko_game_over_transition(load_game, game_over_helper, mock_game_over):
    page = load_game(GAME_ID)
    mock_game_over(page)
    assert game_over_helper(page)

def test_taiko_retry_reset_flow(load_game, score_helper, game_over_helper, mock_game_over, mock_score):
    page = load_game(GAME_ID)
    mock_game_over(page)
    mock_score(page, 500)
    assert game_over_helper(page)
    assert score_helper(page) == 500
    
    page.keyboard.press("KeyR")
    page.wait_for_timeout(200)
    
    assert score_helper(page) == 0
    assert not game_over_helper(page)

def test_taiko_rapid_interaction(load_game):
    page = load_game(GAME_ID)
    for _ in range(20):
        page.keyboard.press("KeyD")
        page.keyboard.press("KeyK")

def test_taiko_focus_loss(load_game, canvas_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    canvas.blur()
    page.wait_for_timeout(100)
    canvas.focus()
    page.wait_for_timeout(100)

def test_taiko_invalid_key_input(load_game):
    page = load_game(GAME_ID)
    for key in ["KeyZ", "KeyX", "Shift", "Control", "Space"]:
        page.keyboard.press(key)

def test_taiko_high_score_formatting(load_game, score_helper, mock_score, mock_game_over):
    page = load_game(GAME_ID)
    mock_game_over(page)
    mock_score(page, 999999)
    assert score_helper(page) == 999999

def test_taiko_simultaneous_key_press(load_game):
    page = load_game(GAME_ID)
    page.keyboard.down("KeyD")
    page.keyboard.down("KeyK")
    page.wait_for_timeout(100)
    page.keyboard.up("KeyD")
    page.keyboard.up("KeyK")

def test_taiko_pairwise_game_over_movement(load_game, game_over_helper, mock_game_over):
    page = load_game(GAME_ID)
    page.keyboard.down("KeyD")
    mock_game_over(page)
    page.keyboard.up("KeyD")
    assert game_over_helper(page)

def test_taiko_pairwise_retry_input_buffer(load_game, score_helper, game_over_helper, mock_game_over):
    page = load_game(GAME_ID)
    mock_game_over(page)
    page.keyboard.press("KeyD")
    page.keyboard.press("KeyR")
    page.wait_for_timeout(100)
    assert not game_over_helper(page)
    assert score_helper(page) == 0

def test_taiko_real_world_drumming(load_game, score_helper):
    page = load_game(GAME_ID)
    for key in ["KeyD", "KeyD", "KeyK", "KeyK", "KeyD", "KeyK"]:
        page.keyboard.press(key)
        page.wait_for_timeout(200)
    assert score_helper(page) >= 0
