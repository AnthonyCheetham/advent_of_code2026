""""""
import time
import copy
import math

def run() -> None:
    print("Q6:")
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
        inputs = load_data("datasets/day6_test_input.dat")
        coords = [(11,20,"1"), (10,22,"2"), (12,20,"3")]
        find_num = "7"
    else:
        inputs = load_data("datasets/day6_input.dat")
        coords = [(47,30,"1"), (29,59,"2"), (56,35,"3")]
        find_num = "2026"

    # Turn to a set of single connection instructions
    instructions = []
    for row in inputs:
        left, right = row.split("-")
        instructions.extend([(left,r) for r in right.split(",")])

    part1_grid = solve_grid(instructions)
    part1 = part1_grid.get_centre_val()

    part2_grid = solve_grid(instructions, coords=coords)
    part2 = part2_grid.pos_in_grid(find_num)
    return [part1, part2]


# Ideas:
# 1. Apply each instruction and keep track of possible grids consistent with all instructions so far
#    - Loop through instructions.
#    - Each time apply it to each possible grid.
#    - Keep track of all the possible outputs to go through next loop.
#    - Explodes quickly but is still just doable.
#    - Simplification: Turn all instructions into x-y (i.e. x-a,b becomes x-a, x-b)
# Optimizations:
#    - Track instructions by type and prioritize:
#         1. Those with 2 lights already on the grid can prune solutions. 
#         2. Those with 1 light already on the grid will grow the number of possibilities.
#         3. Those with 0 lights on the grid can't be processed yet.
#    - Since the grid is a square we can reject any solutions that are too large (didn't help).
#    - Part 2: Can probably prioritize further so we start with 
class Grid(object):
    def __init__(self, grid, size, max_size):
        self.size = size
        if not grid:
            grid = []
            for _ in range(size):
                grid.append(size*["?"])
        self.grid = grid
        self.max_size = max_size # Used to prune solutions  

    def calc_extent(self):
        """Get min and max filled in portion of grid for optimization later."""
        self.min_x = self.size
        self.max_x = 0
        self.min_y = self.size
        self.max_y = 0
        for x,row in enumerate(self.grid):
            # Find the current extent of the grid
            if any([char != "?" for char in row]):
                self.min_x = min(x, self.min_x)
                self.max_x = max(x, self.max_x)
            for y,char in enumerate(row):
                if char != "?":
                    self.min_y = min(y, self.min_y)
                    self.max_y = max(y, self.max_y)

    def pos_in_grid(self, num):
        return next(
            ((row_idx, sublist.index(num)) 
            for row_idx, sublist in enumerate(self.grid) 
            if num in sublist),
            None
        )

    def does_connect(self, left_pos, right_pos):
        manhattan_dist = abs(left_pos[0] - right_pos[0]) + abs(left_pos[1] - right_pos[1])
        if manhattan_dist == 1:
            return True
        else:
            return False

    def copy_with(self, pos, num):
        """Return a copy of the grid with one position changed."""
        # new_grid = [[char for char in row] for row in self.grid]
        new_grid = [row.copy() for row in self.grid]
        new_grid[pos[0]][pos[1]] = num
        new_grid = Grid(new_grid, self.size, self.max_size)

        new_grid.min_x = min(self.min_x, pos[0])
        new_grid.max_x = max(self.max_x, pos[0])
        new_grid.min_y = min(self.min_y, pos[1])
        new_grid.max_y = max(self.max_y, pos[1])
        return new_grid

    def get_valid(self, known_num_pos, new_num):
        # Try each direction and keep a list of which are valid
        valid = []
        x,y = known_num_pos
        for pos in ((x-1,y), (x+1,y), (x,y-1),(x,y+1)):
            if self.grid[pos[0]][pos[1]] == "?":
                new_grid = self.copy_with(pos, new_num)
                if (new_grid.max_x - new_grid.min_x) <= self.max_size:
                    # Ignore it if it would make the grid too large
                    valid.append(new_grid)
        return valid

    def get_all_valid(self, instruction):
        left, right = instruction
        left_pos = self.pos_in_grid(left)
        right_pos = self.pos_in_grid(right)
        
        if left_pos and right_pos:
            # Check if they connect
            if self.does_connect(left_pos, right_pos):
                return [self]
            else:
                return []
        elif left_pos:
            return self.get_valid(left_pos, right)
        elif right_pos:
            return self.get_valid(right_pos, left)
        else:
            print(f"Neither {instruction} in grid!")
            raise Exception()

    def __str__(self):
        x = [" ".join(row) for row in self.grid]
        x = "\n".join(x)
        return x.replace("?",".")

    def get_centre_val(self):
        # All rows that contain at least one number
        xs = [x for x,row in enumerate(self.grid) if row.count("?") != len(row)]
        min_x = min(xs)
        max_x = max(xs)
        # All columns that contain at least one number
        ys = [y for row in self.grid for y,char in enumerate(row) if char != "?"]
        min_y = min(ys)
        max_y = max(ys)
        # Then we know the centre
        x = (max_x + min_x)//2
        y = (max_y + min_y)//2
        return self.grid[x][y]


def prioritize_instructions(instructions, nums_processed):
    pruning = [] # Both numbers are already on the grid -> will prune options
    growing = [] # One number is in the grid -> will grow options
    invalid = [] # No numbers are in the grid -> can't process yet
    for left, right in instructions:
        if left in nums_processed and right in nums_processed:
            pruning.append((left,right))
        elif left in nums_processed or right in nums_processed:
            growing.append((left,right))
        else:
            invalid.append((left,right))
    return pruning, growing, invalid


def initialize_grid(instructions, coords=None):
    # Find how many numbers there are to work out the grid size
    nums = set([])
    for instr in instructions:
        nums.add(instr[0])
        nums.add(instr[1])
    total_nums = len(nums)
    max_size = int(math.sqrt(total_nums))
    if coords:
        size = 2*max_size + 20
    else:
        size = 2*max_size
    # print(f"Found {total_nums} numbers, setting grid size to {size}, max to {max_size}.")

    if not coords:
        # Part 1: Initialize with the first instruction at the centre
        # Take one option from the first instruction
        # This locks in a rotation to reduce duplicates
        # There will still be a reflection duplicate though
        starting_grid = Grid(None, size, max_size)
        starting_grid.grid[size//2][size//2] = instructions[0][0]
        starting_grid.calc_extent()
        starting_grid = starting_grid.get_all_valid(instructions[0])[0]
    
        nums_processed = set([instructions[0][0], instructions[0][1]])
        instructions = instructions[1:]
    else:
        # Part 2: Start the grid with lights in a certain position
        # Rather than work out how big to make the grid, I'll trial and error it
        starting_grid = Grid(None, size, max_size)
        nums_processed = set([])
        for x,y,num in coords:
            starting_grid.grid[x][y] = num
            nums_processed.add(num)
        starting_grid.calc_extent()
    return instructions, nums_processed, starting_grid

def solve_grid(instructions, coords=None):
    # Initialize tracking variables for the loop
    instructions, nums_processed, starting_grid = initialize_grid(instructions, coords=coords)
    possible_grids = [starting_grid]
    
    iter = 0
    # We will prioritize instructions where both numbers are in the grid
    pruning, growing, invalid = prioritize_instructions(instructions, nums_processed)
    while ((len(pruning)+len(growing)+len(invalid)) > 0) and (iter < 10000) and (len(possible_grids) >= 1):
        iter += 1

        new_possible_grids = []
        if len(pruning) > 0:
            instr = pruning.pop(0)
            mode = "prune"
        elif len(growing) > 0:
            instr = growing.pop(0)
            mode = "grow"
            # One of the numbers is new, so add it to the processed list
            nums_processed.add(instr[0])
            nums_processed.add(instr[1])
        else:
            raise Exception("No valid moves")

        for grid in possible_grids:
            options = grid.get_all_valid(instr)
            new_possible_grids.extend(options)

        # Instruction has been processed and we have a new set of possible grids
        possible_grids = new_possible_grids
        if mode == "grow":
            # We can move some growing or invalid instructions into other groups
            new_prune, growing, invalid = prioritize_instructions(growing+invalid, nums_processed)
            pruning.extend(new_prune)

        # if True:
            # num_instr = len(pruning) + len(growing) + len(invalid)
            # print(f"{iter}: {num_instr} instr left, {len(possible_grids)} possibilities")

    if len(possible_grids) == 0:
        print("Impossible!")
        raise Exception()
    elif len(possible_grids) in (1,2):
        return possible_grids[0]
    elif len(possible_grids) > 2:
        print(f"Stopped at {iter}: {len(instructions)} instr, {len(possible_grids)} possibilities")
        return possible_grids[0]

if __name__ == "__main__":
    run()
    # import profiling.tracing
    # profiling.tracing.run("run()")
