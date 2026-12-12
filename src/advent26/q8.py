""""""
import time
import numpy as np

def run() -> None:
    print("Q8:")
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
        inputs = load_data("datasets/day8_test_input.dat")
    else:
        inputs = load_data("datasets/day8_input.dat")

    seed = inputs[0].replace("Seed: ","")
    start = int(inputs[1].replace("Password start: ",""))
    length = int(inputs[2].replace("Password length: ",""))

    part2_start = start + 100_000_000_000_000

    part1 = get_password(seed, start-1, length)
    part2 = get_password(seed, part2_start-1, length)
    
    return [part1, part2]


def get_password(seed, start, length):
    # How many applications do we need?
    m = len(seed)
    n = how_many_iters(m, start+length)
    password = ""
    for ix in range(1, length+1):
        letter = get_letter(start+ix, n, m, seed)
        password += letter
    return password


def how_many_iters(m, x):
    return int(np.ceil(-0.5 + 0.5*np.sqrt(1-8*(m-x))))

## Issue: Originally too many recursions if we called N-1 from N
## Solution: We know the minimum N each letter is from
def get_letter(x,N,m,seed):
    """x = position in word after Nth application, using seed of length m."""
    prev_length = int(m + N*(N-1)/2)
    if x <= m: # First few letters, go straight to seed
        return seed[x-1]
    elif (x) <= prev_length : # From a previous loop
        new_n = how_many_iters(m, x)
        return get_letter(x, new_n, m, seed)
    else: # The logic part that actually applies the rule
        num_extra = x-prev_length
        return get_letter(2*N - num_extra, N-1, m, seed)


if __name__ == "__main__":
    run()
