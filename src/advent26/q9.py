""""""
import time
import numpy as np

# Make board size global to avoid carrying it everywhere
nx = 0
ny = 0
n_hashes = 0

def run() -> None:
    print("Q9:")
    t1 = time.time()
    answers = calc_answers()
    time_taken = time.time() - t1
    print("  Part1:", answers[0])
    print("  Part2:", answers[1])
    print(f"  Time taken: {time_taken:.2f} secs")

def load_data(fn) -> list:
    with open(fn) as myf:
        data = myf.read().splitlines()

    board = []
    for row in data:
        board.append([x for x in row])

    global nx
    global ny
    nx = len(board)
    ny = len(board[0])
    # Count hashes for later
    global n_hashes
    for row in board:
        for char in row:
            if char == "#":
                n_hashes +=1
    return board


def calc_answers(test_input = False) -> list:
    if test_input:
        board = load_data("datasets/day9_test_input.dat")
    else:
        board = load_data("datasets/day9_input.dat")


    loop_and_fill(board)
    # print_board(board)
    part1 = score_board(board)
    # part1 = 0

    print()
    loop_and_fill_two_steps(board)
    # print_board(board)
    part2 = score_board(board)
    # part2 = 0
    
    return [part1, part2]

LEFT_MUST = "-LF"
RIGHT_MUST = "-7J"
ABOVE_MUST = "|7F"
BELOW_MUST = "|JL"

LEFT_OK = "." + LEFT_MUST
RIGHT_OK = "." + RIGHT_MUST
ABOVE_OK = "." + ABOVE_MUST
BELOW_OK ="." + BELOW_MUST

LEFT = (0,-1)
RIGHT = (0,1)
UP = (-1,0)
DOWN = (1,0)

POSSIBLE_MOVES= {
    ".":(UP, DOWN, LEFT, RIGHT),
    "#":(),
    "F":(RIGHT, DOWN),
    "J":(LEFT, UP),
    "7":(LEFT, DOWN),
    "L":(RIGHT, UP),
    "-":(LEFT, RIGHT),
    "|":(UP, DOWN),
}


def print_board(board):
    for row in board:
        print("".join(row))


def score_board(board):
    times = {"|":2, "-":3, "F":5, "7":7, "L":11, "J":13,"#":0,".":0}
    score = 0
    for x,row in enumerate(board):
        for y,char in enumerate(row):
            multiplier = 1+ x + 1000*y
            score += times[char]*multiplier
    return score


def loop_and_fill(board):
    """Repeatedly fill in the board until no more can be filled in."""
    changes = 1
    while changes > 0:
        changes = fill_in_known_traces(board)


def fill_in_known_traces(board):
    # Loop through each position
    n_changed = 0
    for x in range(nx):
        for y in range(ny):
            n_changed += fill_if_known(board, x, y)
    return n_changed


def get_val_edge_safe(board,x,y):
    if x < 0 or x > (nx-1) or y<0 or y>(ny-1):
        return "#"
    else:
        return board[x][y]
    

def fill_if_known(board, x, y) -> int:
    if board[x][y] != '.':
        # Don't overwrite an already known piece
        return 0

    # Possible values for this character
    possible = get_possible(board,x,y)

    old_val = board[x][y]
    if len(possible) == 1:
        val = possible[0]
        board[x][y] = val
    elif len(possible) == 0:
        # print(f"Uh oh: {x,y}, {possible}")
        val = "#"
    else:
        val = "."
    if old_val != val:
        return 1
    else:
        return 0



def get_possible(board, x, y):
    # Determine neighbouring pieces in an edge safe way
    if board[x][y] != ".":
        return [board[x][y]]
    above = get_val_edge_safe(board,x-1,y)
    below = get_val_edge_safe(board,x+1,y)
    left = get_val_edge_safe(board,x,y-1)
    right = get_val_edge_safe(board,x,y+1)

    possible = []
    # Right angles
    if above in ABOVE_OK and right in RIGHT_OK and below not in BELOW_MUST and left not in LEFT_MUST:
        possible.append("L")
    if above in ABOVE_OK and left in LEFT_OK and below not in BELOW_MUST and right not in RIGHT_MUST:
        possible.append("J")
    if below in BELOW_OK and right in RIGHT_OK and above not in ABOVE_MUST and left not in LEFT_MUST:
        possible.append("F")
    if below in BELOW_OK and left in LEFT_OK and above not in ABOVE_MUST and right not in RIGHT_MUST:
        possible.append("7")
    # Straight
    if below in BELOW_OK and above in ABOVE_OK and left not in LEFT_MUST and right not in RIGHT_MUST:
        possible.append("|")
    if right in RIGHT_OK and left in LEFT_OK and above not in ABOVE_MUST and below not in BELOW_MUST:
        possible.append("-")
    return possible


def copy(board):
    new_board = []
    for row in board:
        new_board.append([x for x in row])
    return new_board

def fill_in_two_steps(board):
    """Fill in some squares that have two options, by thinking one step ahead and
    eliminating options that cause a loop."""
    # Loop through positions and count how many options there are for neighbouring spaces
    changes = 0
    for x in range(nx):
        for y in range(ny):
            char = board[x][y]
            possible = get_possible(board,x,y)
            if len(possible) == 2:
                # Try each option and see if it causes a loop
                board_copy = copy(board)
                board_copy[x][y] = possible[0]

                # This produces some nonsensical boards, which could be used as a quick
                # failure condition, but it still works without that.
                # Apply the logic again
                fill_in_known_traces(board_copy)

                # Check for loop
                if is_in_loop(board_copy, x, y):
                    # print(f"First check: ({x},{y}) must be {possible[1]}, not {possible[0]}")
                    board[x][y] = possible[1]
                    changes += 1

                # Otherwise see if the other option causes a loop
                board_copy = copy(board)
                board_copy[x][y] = possible[1]
                fill_in_known_traces(board_copy) # Apply the logic again

                # Check for loop
                if is_in_loop(board_copy, x, y):
                    # print(f"Second check: ({x},{y}) must be {possible[0]} not {possible[1]}")
                    board[x][y] = possible[0]
                    changes += 1
    return changes


def is_in_loop(board, start_x, start_y):
    """Follow known directions and return True if it forms a loop."""
    path_length = 1
    last_move = (0,0)
    last_pos = (None, None)
    pos = (start_x, start_y)

    # Do one iteration manually so we pick a direction to start
    char = board[start_x][start_y]
    moves = POSSIBLE_MOVES[char]
    last_move = moves[0]
    pos = (pos[0] + last_move[0], pos[1] + last_move[1])

    while pos != (start_x, start_y):
        char = board[pos[0]][pos[1]]
        moves = list(POSSIBLE_MOVES[char])
        # Remove backwards
        if (-last_move[0], -last_move[1]) in moves:
            moves.remove((-last_move[0], -last_move[1]))
        # If we have multiple options we're not in a closed loop yet
        if len(moves) > 1:
            return False
        
        # Else move there
        last_move = moves[0]
        pos = (pos[0] + last_move[0], pos[1] + last_move[1])
        path_length += 1
    if path_length == (nx*ny-n_hashes):
        return False # It's the length of the entire board, not a loop
    return True


def loop_and_fill_two_steps(board):
    """Repeatedly fill in the board until no more can be filled in."""
    changes = 1
    while changes > 0:
        changes = fill_in_two_steps(board)
        fill_in_known_traces(board)


if __name__ == "__main__":
    run()
