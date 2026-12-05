""""""
import time

def run() -> None:
    print("Q1:")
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
        ids = load_data("datasets/day1_test_input.dat")
    else:
        ids = load_data("datasets/day1_input.dat")
    item_counts = {}
    for id in ids:
        item_counts[id] = item_counts.get(id,0) + 1

    sorted_counts = sorted(item_counts.items(), reverse=True, key=lambda item: item[1])
    most_common = [int(x[0]) for x in sorted_counts]
    part1 = most_common[0]*most_common[1]*most_common[2]

    part2 = most_common[-1]*most_common[-2]*most_common[-3]
    return [part1, part2]


if __name__ == "__main__":
    run()
