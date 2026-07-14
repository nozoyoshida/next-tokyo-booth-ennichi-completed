import pytest
import time

GAME_ID = "minesweeper"

def test_minesweeper_initial_state(load_game, canvas_helper, score_helper, game_over_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    assert canvas is not None
    assert canvas.is_visible()
    
    score = score_helper(page)
    assert score == 0
    
    assert not game_over_helper(page)

def test_minesweeper_gameplay_input(load_game, canvas_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    canvas.focus()
    
    box = canvas.bounding_box()
    if box:
        page.mouse.click(box["x"] + box["width"]/2, box["y"] + box["height"]/2)
        page.mouse.click(box["x"] + box["width"]/2 + 30, box["y"] + box["height"]/2, button="right")

def test_minesweeper_score_increase(load_game, score_helper, mock_score):
    page = load_game(GAME_ID)
    mock_score(page, 1)
    assert score_helper(page) == 1

def test_minesweeper_game_over_transition(load_game, game_over_helper, mock_game_over):
    page = load_game(GAME_ID)
    mock_game_over(page)
    assert game_over_helper(page)

def test_minesweeper_retry_reset_flow(load_game, score_helper, game_over_helper, mock_game_over, mock_score):
    page = load_game(GAME_ID)
    mock_game_over(page)
    mock_score(page, 15)
    assert game_over_helper(page)
    assert score_helper(page) == 15
    
    page.keyboard.press("KeyR")
    page.wait_for_timeout(200)
    
    assert score_helper(page) == 0
    assert not game_over_helper(page)

def test_minesweeper_rapid_interaction(load_game, canvas_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    box = canvas.bounding_box()
    if box:
        for offset in range(5):
            page.mouse.click(box["x"] + 20 * offset, box["y"] + 20)

def test_minesweeper_focus_loss(load_game, canvas_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    canvas.blur()
    page.wait_for_timeout(100)
    canvas.focus()
    page.wait_for_timeout(100)

def test_minesweeper_invalid_key_input(load_game):
    page = load_game(GAME_ID)
    for key in ["KeyZ", "KeyX", "Shift", "Control", "Space"]:
        page.keyboard.press(key)

def test_minesweeper_high_score_formatting(load_game, score_helper, mock_score):
    page = load_game(GAME_ID)
    mock_score(page, 999999)
    assert score_helper(page) == 999999

def test_minesweeper_simultaneous_key_press(load_game):
    page = load_game(GAME_ID)
    page.keyboard.down("ArrowLeft")
    page.keyboard.down("ArrowRight")
    page.wait_for_timeout(100)
    page.keyboard.up("ArrowLeft")
    page.keyboard.up("ArrowRight")

def test_minesweeper_pairwise_game_over_movement(load_game, game_over_helper, mock_game_over):
    page = load_game(GAME_ID)
    page.keyboard.down("ArrowLeft")
    mock_game_over(page)
    page.keyboard.up("ArrowLeft")
    assert game_over_helper(page)

def test_minesweeper_pairwise_retry_input_buffer(load_game, score_helper, game_over_helper, mock_game_over):
    page = load_game(GAME_ID)
    mock_game_over(page)
    page.keyboard.press("ArrowLeft")
    page.keyboard.press("KeyR")
    page.wait_for_timeout(100)
    assert not game_over_helper(page)
    assert score_helper(page) == 0

def test_minesweeper_real_world_sweep(load_game, score_helper, canvas_helper, game_over_helper, mock_game_over):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    box = canvas.bounding_box()
    if box:
        page.mouse.click(box["x"] + 20, box["y"] + 20)
        page.wait_for_timeout(200)
        page.mouse.click(box["x"] + 50, box["y"] + 20, button="right")
        page.wait_for_timeout(200)
        page.mouse.click(box["x"] + 20, box["y"] + 50)
        page.wait_for_timeout(200)
        
    mock_game_over(page)
    assert game_over_helper(page)
    page.keyboard.press("KeyR")
    page.wait_for_timeout(200)
    assert not game_over_helper(page)
    assert score_helper(page) == 0
