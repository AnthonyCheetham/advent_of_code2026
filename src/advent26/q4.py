""""""
import time
from functools import cache

def run() -> None:
    print("Q4:")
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
        barcodes = load_data("datasets/day4_test_input.dat")
    else:
        barcodes = load_data("datasets/day4_input.dat")
    part1 = get_shortest_instruction_length(barcodes)
    # Part 2 says it's one barcode instead of multiple
    long_barcode = ["".join(barcodes)]
    part2 = get_shortest_instruction_length(long_barcode)
    return [part1, part2]


def get_shortest_instruction_length(barcodes):
    total_length = 0
    for barcode in barcodes:
        n = len(barcode)
        best_length = n
        for length in range(1, len(barcode)):
            if is_valid_instruction_length(barcode, length):
                best_length = length
                break
        total_length += best_length
    return total_length


def is_valid_instruction_length(barcode:str, length:int):
    # Split the barcode into the pieces so we can compare they're equal
    splits = []
    ix = 0
    n = len(barcode)
    while ix < n:
        splits.append(barcode[ix:ix+length])
        ix += length
    return check_equal(splits)


def check_equal(splits):
    template_string = splits[0] # must be the longest
    length = len(template_string)
    for s in splits[1:]:
        for char_ix in range(length):
            if char_ix >= len(s):
                # We reached the end of the last string
                continue
            elif s[char_ix] == "?":
                # Accept wildcard and move to next letter
                continue
            elif template_string[char_ix] == "?" and s[char_ix] != "?":
                # Replace the wildcard with the letter we found
                template_string = template_string[0:char_ix] + s[char_ix] + template_string[char_ix+1:]
            elif template_string[char_ix] != s[char_ix]:
                return False
    return True


if __name__ == "__main__":
    run()
