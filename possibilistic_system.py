from collections import defaultdict
from visualize import visualize_static
import re

VIS_FRAMES = [] #each entry - dict describing an animation frame

def read_input_file(filename):
    with open(filename, "r") as f:
        lines = [line.strip() for line in f if line.strip()]
    
    num_steps = int(lines[0].split(":")[1].strip())
    ultimate_origin = lines[1].split(":")[1].strip()
    ultimate_destination = lines[2].split(":")[1].strip()

    segments = []
    i = 3

    max_prereqs = 0
    max_constraints = 0

    raw_steps = []

    for _ in range(num_steps):
        origin = lines[i].split(":", 1)[1].strip()
        destination = lines[i+1].split(":", 1)[1].strip()

        constraints = [c.strip().lower() for c in lines[i+2].split(":", 1)[1].split(",") if c.strip()]
        prereqs = [p.strip().lower() for p in lines[i+3].split(":", 1)[1].split(",") if p.strip()]

        max_prereqs = max(max_prereqs, len(prereqs))
        max_constraints = max(max_constraints, len(constraints))

        probs = {}
        j = i + 4
        while j < len(lines) and lines[j].startswith("Probability"):
            name = re.findall(r'"(.+?)"', lines[j])[0].lower()
            value = float(lines[j].split(":")[1])
            probs[name] = value
            j += 1

        raw_steps.append((origin, destination, prereqs, constraints, probs))
        i = j
    
    start_node = lines[-2].split(":", 1)[1].strip()
    end_node = lines[-1].split(":", 1)[1].strip()

    for origin, destination, prereqs, constraints, probs in raw_steps:
        row = [origin, destination]

        #prereqs
        for k in range(max_prereqs):
            if k < len(prereqs):
                row.append(probs[prereqs[k]])
            else:
                row.append(1.0)
        #constraints
        for k in range(max_constraints):
            if k < len(constraints):
                row.append(probs[constraints[k]])
            else:
                row.append(0.0)

        segments.append(row)

    return (num_steps, max_prereqs, max_constraints, ultimate_origin, ultimate_destination, segments, start_node, end_node)

num_steps, num_prereqs, num_constraints, ultimate_origin, ultimate_destination, segments, start_node, end_node = read_input_file("Input.txt")

print("max prereqs:", num_prereqs)
print("max constraints:", num_constraints)
print("first segment row:", segments[0])



print("\nSegments created:")
for seg in segments:
    print(seg)

# Function to find possibility for a segment
def calculate_possibility(probabilities, num_prereqs, num_constraints):
    #total = num_prereqs + num_constraints
    results = []

    for i in range(num_prereqs):
        results.append(float(probabilities[i]))

    for j in range(num_constraints):
        index = num_prereqs + j
        results.append(1 - float(probabilities[index]))

    if not results:
        return 1.0
    return min(results)

# Make a dictionary to store the possibilities for each segment
possibilities = {
    (row[0], row[1]): calculate_possibility(row[2:], num_prereqs, num_constraints)
    for row in segments
}

# Print segment possibilities
for (start, end), possibility in possibilities.items():
    print(f"Segment {start}-{end}: Poss = {possibility}")

# Make a graph from the segments
graph = defaultdict(list)
for start, end, *probs in segments:
    graph[start].append(end)
print("\nGraph adjacency list: ")
for k, v in graph.items():
    print(k, "->", v)

# Function to find all paths using Depth-First Search
def find_all_paths(graph, current_node, end, path=None):
    if path is None:
        path = []
    path = path + [current_node]

    #log entering node
    VIS_FRAMES.append({"type": "enter", "path": path.copy()})

    # Check if reached the end node
    if current_node == end:
        #log found path
        VIS_FRAMES.append({"type": "found", "path": path.copy()})
        return [path]
    
    # Check if the current node is a dead end
    if current_node not in graph:
        #log a dead end
        VIS_FRAMES.append({"type": "deadend", "path": path.copy()})
        return []
    
    paths = []
    for node in graph[current_node]:
        if node not in path:  # Make sure not to revisit nodes
            newpaths = find_all_paths(graph, node, end, path)
            for newpath in newpaths:
                paths.append(newpath)

    #log backtrack
    VIS_FRAMES.append({"type": "backtrack", "path": path.copy()})
    return paths

# Function to find possibility of a path
def calculate_path_possibility(path, possibilities):
    try:
        return min(possibilities[(path[i], path[i+1])] for i in range(len(path) - 1))
    except KeyError as e:
        print(f"Missing segment: {e}")
        return None

# Find all paths from start to end
all_paths = find_all_paths(graph, start_node, end_node)

# Find possibilities for all paths saved in a tuple
path_possibilities = {
    tuple(path): calculate_path_possibility(path, possibilities)
    for path in all_paths
}

# Filter out paths that couldn't be calculated because of missing segments
path_possibilities = {path: poss for path, poss in path_possibilities.items() if poss is not None}

# Print path possibilities
for path, possibility in path_possibilities.items():
    print(f"Possibility of Path {'-'.join(path)}: {possibility}")

# Find the best path
best_path = None
if path_possibilities:
    best_path = max(path_possibilities, key=path_possibilities.get)
    print(f"Choosing Path {'-'.join(best_path)} with Possibility {path_possibilities[best_path]}")
else:
    print("No valid paths found")
if best_path:
    VIS_FRAMES.append({"type": "best", "path": list(best_path), "score": path_possibilities[best_path]})

# Function to find additional paths from middle nodes
def find_additional_paths(graph, end, best_path):
    additional_paths = []
    for node in best_path[1:-1]:  # Middle nodes
        paths = find_all_paths(graph, node, end)
        additional_paths.extend(paths)
    return additional_paths

# Find additional paths if there are any
best_additional_path = None
if path_possibilities:
    #visited = set(best_path)

    additional_paths = find_additional_paths(graph, end_node, best_path)

    additional_path_possibilities = {
        tuple(path): calculate_path_possibility(path, possibilities)
        for path in additional_paths
    }

    # Filter out paths that couldn't be calculated due to missing segments
    additional_path_possibilities = {path: poss for path, poss in additional_path_possibilities.items() if poss is not None}

    # Print additional path possibilities
    for path, possibility in additional_path_possibilities.items():
        print(f"Possibility of Path {'-'.join(path)}: {possibility}")

    if additional_path_possibilities:
        best_additional_path = max(additional_path_possibilities, key=additional_path_possibilities.get)
        print(f"Choosing Path {'-'.join(best_additional_path)} with Possibility {additional_path_possibilities[best_additional_path]}")
    else:
        print("No valid additional paths found")
if best_additional_path:
    VIS_FRAMES.append({"type": "best_additional", "path": list(best_additional_path), "score": additional_path_possibilities[best_additional_path]})

# Print the full chosen path
if best_additional_path:
    pivot = best_additional_path[0] #node where the additional path starts
    pivot_index = best_path.index(pivot) #where that node appears in best_path
    full_path = best_path[:pivot_index] + best_additional_path
    print(f"Full chosen path: {'-'.join(full_path)}")
else:
    full_path = best_path

VIS_FRAMES.append({
    "type": "final",
    "path": list(full_path)
})

pos_override = {
    "A": (0, 4),
    "B": (-1, 3),
    "C": (1, 3),
    "D": (-2, 2),
    "E": (0, 2),
    "F": (2, 2),
    "G": (0, 1),
    "H": (0, 0),
}

visualize_static(
    graph, 
    possibilities,
    full_path,
    start_node,
    end_node,
    out_png="final_path.png",
    pos_override=pos_override
)