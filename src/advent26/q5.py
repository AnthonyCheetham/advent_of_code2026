""""""
import time
import re

def run() -> None:
    print("Q5:")
    t1 = time.time()
    answers = calc_answers()
    time_taken = time.time() - t1
    print("  Part1:", answers[0])
    print("  Part2:", answers[1])
    print(f"  Time taken: {time_taken:.2f} secs")

def load_data(fn) -> list:
    with open(fn) as myf:
        data = myf.read().splitlines()
    return data[0].split(' ')


def calc_answers(test_input = False) -> list:
    if test_input:
        inputs = load_data("datasets/day5_test_input.dat")
    else:
        inputs = load_data("datasets/day5_input.dat")

    buttons = [Button(text) for text in inputs]
    part1 = find_possible_nums_3_presses(buttons)
    part2 = find_possible_nums_inf_presses(buttons)
    return [part1, part2]


class Button(object):
    def __init__(self, button_text:str):
        # Remove []
        button_text = button_text.replace("[","").replace("]","")
        # Work out function of the button
        # Assume the text only contains single digits
        if button_text[0] == "*":
            self.multiplier = int(button_text[1:])
            self.apply = self.multiply
            self.debug = f"Text: {button_text}. Multiplier: {self.multiplier}"
        elif button_text[0] == "/":
            self.divisor = int(button_text[1:])
            self.apply = self.divide
            self.debug = f"Text: {button_text}. Divisor: {self.divisor}"
        elif "->" in button_text:
            self.replace_metadata = [button_text[0], button_text[-1]]
            self.apply = self.replace
            self.debug = f"Text: {button_text}. Replace: {self.replace_metadata}"
        elif button_text == "oct":
            self.apply = self.oct
            self.debug = f"Text: {button_text}. Dec -> Oct"
        elif button_text == "bksp":
            self.apply = self.backspace
            self.debug = f"Text: {button_text}. Backspace"
        elif button_text in ["0","1","2","3","4","5","6","7","8","9"]:
            self.apply = self.append
            self.append_num = button_text
            self.debug = f"Text: {button_text}. Append {self.append_num}"
        else:
            self.debug = f"Unknown button: {button_text}"

    def multiply(self, num:str) -> str:
        return str(self.multiplier * int(num))
    
    def divide(self, num:str) -> str: # Separate function so we can do integer division
        return str(int(num)//self.divisor)

    def replace(self, num:str) -> str:
        return num.replace(self.replace_metadata[0], self.replace_metadata[1])

    def oct(self, num:str) -> str:
        return format(int(num), 'o')

    def backspace(self, num:str) -> str:
        res = num[:-1]
        if len(res) == 0: # Handle deleting the last number
            res = "0"
        return res

    def append(self, num:str) -> str:
        if num == "0":
            return self.append_num
        else:
            return num + self.append_num
    def debug_apply(self, num:str):
        res = self.apply(num)
        print(self.debug + f". {num} -> {res}")
        return res

    def safe_apply(self, num:str) -> str:
        # For part 2, don't apply if it would cause the number to go above 4 digits
        res = self.apply(num)
        if len(res) > 4:
            return num
        return res

    def __str__(self):
        return self.debug
    def __repr__(self):
        return self.debug

def find_possible_nums_3_presses(buttons):
    # Simple way: 3 for loops
    outcomes = set(())
    for b1 in buttons:
        for b2 in buttons:
            for b3 in buttons:
                res = "0"
                res = b1.apply(res)
                res = b2.apply(res)
                res = b3.apply(res)
                outcomes.add(res)
    return sum([int(x) for x in outcomes])

def find_possible_nums_inf_presses(buttons):
    # Do a search, but stop if we reach somewhere we have already been
    to_explore = set(("0", b) for b in buttons)
    already_explored = set(())
    outcomes = set(())
    # iters = 0 # For debug
    while len(to_explore) > 0:
        # Get the next item and record it as done
        res, button = to_explore.pop()
        already_explored.add((res, button))
        
        # Apply the button press
        new_res = button.safe_apply(res)
        outcomes.add(new_res)

        # Find new combinations we haven't already explored
        for b in buttons:
            possible = (new_res, b)
            if possible not in already_explored:
                to_explore.add(possible)
        # iters += 1
        # if (iters % 100) == 0:
        #     print(f"{iters}: {len(to_explore)} to explore, {len(outcomes)} found")
    return sum([int(x) for x in outcomes])


if __name__ == "__main__":
    run()
