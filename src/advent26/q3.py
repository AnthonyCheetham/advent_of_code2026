""""""
import time
from functools import cache

def run() -> None:
    print("Q3:")
    t1 = time.time()
    answers = calc_answers()
    time_taken = time.time() - t1
    print("  Part1:", answers[0])
    print("  Part2:", answers[1])
    print(f"  Time taken: {time_taken:.2f} secs")

def load_data(fn) -> list:
    with open(fn) as myf:
        data = myf.read().splitlines()
    return data


def calc_answers(test_input = False) -> list:
    if test_input:
        tree_map = load_data("datasets/day3_test_input.dat")
    else:
        tree_map = load_data("datasets/day3_input.dat")
    part1 = count_squares(tree_map, allow_rotated = False)
    part2 = count_squares(tree_map, allow_rotated = True)
    return [part1, part2]


def is_tree(tree_map,pos):
    return tree_map[pos[0]][pos[1]] == "#"
    

def count_squares(tree_map, allow_rotated = False):
    # Find positions of all hashes
    n = len(tree_map) # assume square grid
    hashes = [(x,y) for x in range(n) for y in range(n) if tree_map[x][y] == "#"]
    # Loop through pairs that would be corners
    n_squares = 0
    for ix1 in range(len(hashes)):
        p1 = hashes[ix1]
        for ix2 in range(ix1+1, len(hashes)):
            p4 = hashes[ix2]
            # Calculate the other corners of the square and check
            if allow_rotated:
                dx = p4[0] - p1[0]
                dy = p4[1] - p1[1]
                p2 = (p4[0]-dy, p4[1]+dx)
                p3 = (p2[0]-dx, p2[1]-dy)
                # Must be within grid
                if (p2[0] >= n) or (p2[1]>=n) or (p3[0]>=n) or (p3[1]>=n):
                    continue
                if (p2[0]<0) or (p2[1]<0) or (p3[0]<0) or (p3[1]<0):
                    continue
                # We will double count unless we only count those where p1 -> p4 is clockwise
                if dy <= 0:
                    continue

            else:
                p2 = (p1[0], p4[1])
                p3 = (p4[0], p1[1])
                # Must be a square (equal side lengths)
                if (p4[0] - p1[0]) != (p4[1] - p1[1]):
                    continue

            # Check the map rather than search the list of hashes
            if is_tree(tree_map,p1) and is_tree(tree_map,p2) and is_tree(tree_map,p3) and is_tree(tree_map,p4):
                n_squares +=1

    return n_squares

if __name__ == "__main__":
    run()
