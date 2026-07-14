import pytest
import time

GAME_ID = "memory"

def test_memory_initial_state(load_game, canvas_helper, score_helper, game_over_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    assert canvas is not None
    assert canvas.is_visible()
    
    score = score_helper(page)
    assert score == 0
    
    assert not game_over_helper(page)

def test_memory_gameplay_input(load_game, canvas_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    canvas.focus()
    
    cards = page.locator(".card, button, [data-testid*='card']")
    if cards.count() > 0:
        cards.first.click()
    else:
        box = canvas.bounding_box()
        if box:
            page.mouse.click(box["x"] + box["width"]/4, box["y"] + box["height"]/4)

def test_memory_score_increase(load_game, score_helper, mock_score):
    page = load_game(GAME_ID)
    mock_score(page, 2)
    assert score_helper(page) == 2

def test_memory_game_over_transition(load_game, game_over_helper, mock_game_over):
    page = load_game(GAME_ID)
    mock_game_over(page)
    assert game_over_helper(page)

def test_memory_retry_reset_flow(load_game, score_helper, game_over_helper, mock_game_over, mock_score):
    page = load_game(GAME_ID)
    mock_game_over(page)
    mock_score(page, 12)
    assert game_over_helper(page)
    assert score_helper(page) == 12
    
    page.keyboard.press("KeyR")
    page.wait_for_timeout(200)
    
    assert score_helper(page) == 0
    assert not game_over_helper(page)

def test_memory_rapid_interaction(load_game, canvas_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    box = canvas.bounding_box()
    if box:
        for offset in range(5):
            page.mouse.click(box["x"] + 50 * offset, box["y"] + 50)
            page.mouse.click(box["x"] + 50 * offset, box["y"] + 150)

def test_memory_focus_loss(load_game, canvas_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    canvas.blur()
    page.wait_for_timeout(100)
    canvas.focus()
    page.wait_for_timeout(100)

def test_memory_invalid_key_input(load_game):
    page = load_game(GAME_ID)
    for key in ["KeyZ", "KeyX", "Shift", "Control", "Space"]:
        page.keyboard.press(key)

def test_memory_high_score_formatting(load_game, score_helper, mock_score):
    page = load_game(GAME_ID)
    mock_score(page, 999999)
    assert score_helper(page) == 999999

def test_memory_simultaneous_key_press(load_game):
    page = load_game(GAME_ID)
    page.keyboard.down("ArrowLeft")
    page.keyboard.down("ArrowRight")
    page.wait_for_timeout(100)
    page.keyboard.up("ArrowLeft")
    page.keyboard.up("ArrowRight")

def test_memory_pairwise_game_over_movement(load_game, game_over_helper, mock_game_over):
    page = load_game(GAME_ID)
    page.keyboard.down("ArrowLeft")
    mock_game_over(page)
    page.keyboard.up("ArrowLeft")
    assert game_over_helper(page)

def test_memory_pairwise_retry_input_buffer(load_game, score_helper, game_over_helper, mock_game_over):
    page = load_game(GAME_ID)
    mock_game_over(page)
    page.keyboard.press("ArrowLeft")
    page.keyboard.press("KeyR")
    page.wait_for_timeout(100)
    assert not game_over_helper(page)
    assert score_helper(page) == 0

def test_memory_real_world_match(load_game, score_helper, canvas_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    box = canvas.bounding_box()
    if box:
        for i in range(4):
            page.mouse.click(box["x"] + 100 + i*50, box["y"] + 100)
            page.wait_for_timeout(200)
    assert score_helper(page) >= 0

def test_memory_mismatch_timeout_corruption(load_game, canvas_helper):
    page = load_game(GAME_ID)
    canvas = canvas_helper(page)
    box = canvas.bounding_box()
    assert box is not None
    
    # Start game by pressing Space
    page.keyboard.press("Space")
    page.wait_for_timeout(100)
    
    def click_card(col, row):
        x = box["x"] + 150 + col * 130 + 55
        y = box["y"] + 70 + row * 130 + 55
        page.mouse.click(x, y)
        page.wait_for_timeout(100)

    # Click (0, 0) and (1, 0) to start a mismatch timeout (1000ms)
    click_card(0, 0)
    click_card(1, 0)
    
    # Press R to reset/restart the game
    page.keyboard.press("KeyR")
    page.wait_for_timeout(100)
    
    # Now in the new game, click (1, 0) -> index 1
    click_card(1, 0)
    
    # Wait for the stale timeout of the first game to fire
    page.wait_for_timeout(1100)
    
    # Click (2, 0) -> index 2
    click_card(2, 0)
    
    # Wait for the mismatch timeout of the second game to potentially fire (1100ms)
    page.wait_for_timeout(1100)
    
    # Inspect card states
    cards = page.evaluate("window.cards")
    
    # If the bug happened, cards[1] and cards[2] will both be stuck faceUp without being matched
    assert not (cards[1]["isFaceUp"] and cards[2]["isFaceUp"] and not cards[1]["isMatched"])

