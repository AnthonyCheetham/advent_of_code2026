""""""
import time
from functools import cache

def run() -> None:
    print("Q2:")
    t1 = time.time()
    answers = calc_answers()
    time_taken = time.time() - t1
    print("  Part1:", answers[0])
    print("  Part2:", answers[1])
    print(f"  Time taken: {time_taken:.2f} secs")

def load_data(fn) -> list:
    with open(fn) as myf:
        data = myf.read().splitlines()
    return data[0]


def calc_answers(test_input = False) -> list:
    if test_input:
        instructions = load_data("datasets/day2_test_input.dat")
    else:
        instructions = load_data("datasets/day2_input.dat")
    # Sum distance moved for a list of commands
    part1 = 0 # distance
    before = "r"
    for after in instructions:
        part1 += dist_to(before, after)
        before = after # start here next loop

    # Part 2: can rearrange the inputs to get max distance
    # 1. Count how many of each letter
    # 2. Loop until there are no more letters
    # 3. Each loop pick the letter with the max distance and update
    part2 = 0
    counts = {}
    for l in instructions:
        counts[l] = counts.get(l,0) + 1
    before = "r"
    for _ in range(len(instructions)):
        # Calculate distance to each remaining option
        options = [c for c in counts if counts[c] > 0]
        dists = [dist_to(before, o) for o in options]
        part2 += max(dists)
        # Update options left and current position
        before = max(zip(options, dists), key=lambda item: item[1])[0]
        counts[before] -= 1
        # print("")

    return [part1, part2]

@cache
def dist_to(before, after):
    pattern = "roygbvroygbv"
    # Start the pattern at the right point
    pattern = pattern[pattern.find(before)+1:]
    # Distance is the location of the letter we're looking for
    return pattern.find(after)+1 # +1 to account for 0 indexing

if __name__ == "__main__":
    run()
