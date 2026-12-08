""""""
import time
import numpy as np

def run() -> None:
    print("Q7:")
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
        inputs = load_data("datasets/day7_test_input.dat")
    else:
        inputs = load_data("datasets/day7_input.dat")

    # Create parseable objects from each o
    instructions = {} # Use a dictionary to label each one by the node it defines
    for row in inputs:
        instr = Instruction(row)
        instructions[instr.root] = instr

    part1 = instructions["SHOVEL"].get_position(instructions)
    part2 = solve_all(inputs, "X")
    return [part1, part2]


class Instruction(object):
    def __init__(self, text:str):
        root, remaining = text.split(" ",1)
        self.position = None # Will be filled in once known

        if remaining[0:5] == "is at":
            ### Type 1: Known position
            self.type = "absolute"
            x,y = remaining[6:].split(",")
            self.position = (int(x), int(y))

        elif remaining[0:10] == "is between":
            ### Type 2: Mid-way between 2 nodes
            self.type = "between"
            self.between = remaining[11:].split(" and ")

        elif remaining[0:3] == "is ":
            ### Type 3: Relative to 1 node
            self.type = "relative"
            x,y = remaining[3:].split(" ")[0].split(",")
            self.distance = (int(x), int(y))
            self.relative_to = remaining.split("from ")[1]
            # print(f"Relative: {self.distance} from {self.relative_to}")

        else:
            print(f"Unknown: {remaining}")

        self.root = root# Which node this defines

    def get_position(self, instructions):
        if self.position:
            return self.position
        elif self.type == "between":
            node1 = instructions[self.between[0]]
            node2 = instructions[self.between[1]]
            pos1 = node1.get_position(instructions)
            pos2 = node2.get_position(instructions)
            self.position = ( (pos1[0]+pos2[0])//2 , (pos1[1]+pos2[1])//2 )
            return self.position
        elif self.type == "relative":
            node1 = instructions[self.relative_to]
            pos1 = node1.get_position(instructions)
            self.position = (pos1[0]+self.distance[0], pos1[1]+self.distance[1])
            return self.position
        else:
            error_text = f"Don't know position of {self.root}. Type: {self.type}"
            raise Exception(error_text)


# For part 2 we also need to account for those nodes that aren't directly defined
# I tried two things: adding indirect references to nodes, and solving them iteratively
# However, it looks like we need to treat them as a system of linear equations and solve them
# I'm just going to use numpy.

class Index(object):
    def __init__(self):
        """Tracks the index of each node in the linalg matrix"""
        self.location_map = {}
        self.loc_ix = 0
    def get(self, node):
        if node not in self.location_map:
            self.location_map[node] = self.loc_ix
            self.loc_ix += 1
        return self.location_map[node]

def solve_all(inputs: list, requested_node):
    # Loop through all instructions and record the metadata we need.
    # We'll add them to the matrix later once we know how big it is
    # Each row will have a list of ()

    # Work out how many nodes there are ahead of time
    big_str = " ".join(inputs)
    import re
    nodes = [x.replace(" ","").replace(",","").replace("\n","") for x in re.findall(r"[A-Z]+(?:[ \n]|$)",big_str)]
    n = len(set(nodes))
    print(f"Nodes: {n}")

    eqns = np.zeros(shape=(len(inputs),n))
    pos = np.zeros(shape=(len(inputs),2)) # x,y

    index = Index()

    for row_ix,row in enumerate(inputs):
        root, remaining = row.split(" ",1)
        root_ix = index.get(root)
        if remaining[0:5] == "is at":
            ### Type 1: Known position
            ### eqn of form a = b
            x,y = remaining[6:].split(",")
            eqns[row_ix,root_ix] = 1
            pos[row_ix,:] = [x,y]

        elif remaining[0:10] == "is between":
            ### Type 2: Mid-way between 2 nodes
            ### eqn of form: 0.5*p1 + 0.5*p2 - root = 0
            between = remaining[11:].split(" and ")
            p1 = index.get(between[0])
            p2 = index.get(between[1])
            eqns[row_ix,p1] = 0.5
            eqns[row_ix,p2] = 0.5
            eqns[row_ix,root_ix] = -1
            pos[row_ix,:] = 0

        elif remaining[0:3] == "is ":
            ### Type 3: Relative to 1 node
            ### eqn of form: root - rel = a
            x,y = remaining[3:].split(" ")[0].split(",")
            relative_to = remaining.split("from ")[1]
            rel = index.get(relative_to)
            eqns[row_ix,rel] = -1
            eqns[row_ix,root_ix] = 1
            pos[row_ix,:] = [int(x), int(y)]

    # Solve it
    res = np.linalg.lstsq(eqns, pos)[0]
    # Turn into map for each node
    final_pos = {}
    for node in index.location_map:
        final_pos[node] = res[index.location_map[node]]

    answer = final_pos[requested_node]
    return (int(answer[0]), int(answer[1]))
    

if __name__ == "__main__":
    run()
