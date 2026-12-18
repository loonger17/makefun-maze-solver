"""Solve every maze in the single make.fun input file."""

import os


def _straight_path_distance(maze, stride, start, end):
    if start // stride == end // stride:
        step = 1 if start < end else -1
        cell = start + step
        while cell != end:
            if maze[cell] != 46:
                return None
            cell += step
        return abs(end - start)

    if start % stride == end % stride:
        step = stride if start < end else -stride
        cell = start + step
        while cell != end:
            if maze[cell] != 46:
                return None
            cell += step
        return abs(end - start) // stride

    return None


def shortest_path(maze):
    width = maze.find(b"\n")
    if width < 0:
        width = len(maze)
    stride = width + 1
    start = maze.find(b"S")
    end = maze.find(b"E")

    # An obstacle-free rectangle always admits a Manhattan shortest path.
    if b"#" not in maze:
        return abs(start // stride - end // stride) + abs(
            start % stride - end % stride
        )

    straight_distance = _straight_path_distance(maze, stride, start, end)
    if straight_distance is not None:
        return straight_distance

    # Newlines separate rows. Wall rows also guard the top and bottom edges.
    grid = bytearray(b"#" * stride)
    grid.extend(maze)
    grid.append(35)
    grid.extend(b"#" * stride)
    start += stride
    end += stride
    grid[start] = 1
    grid[end] = 2
    frontier = [start]
    opposite = [end]
    mark = 1
    other_mark = 2
    distance = 0

    while frontier and opposite:
        # Expand a complete layer from the smaller side. The sum of expanded
        # depths gives the shortest distance when the two searches meet.
        if len(frontier) > len(opposite):
            frontier, opposite = opposite, frontier
            mark, other_mark = other_mark, mark
        distance += 1
        following = []
        append = following.append
        for cell in frontier:
            neighbor = cell - 1
            value = grid[neighbor]
            if value == other_mark:
                return distance
            if value == 46:
                grid[neighbor] = mark
                append(neighbor)

            neighbor = cell + 1
            value = grid[neighbor]
            if value == other_mark:
                return distance
            if value == 46:
                grid[neighbor] = mark
                append(neighbor)

            neighbor = cell - stride
            value = grid[neighbor]
            if value == other_mark:
                return distance
            if value == 46:
                grid[neighbor] = mark
                append(neighbor)

            neighbor = cell + stride
            value = grid[neighbor]
            if value == other_mark:
                return distance
            if value == 46:
                grid[neighbor] = mark
                append(neighbor)
        frontier = following
    return -1


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    with os.scandir(input_dir) as entries:
        name = next(
            entry.name
            for entry in entries
            if entry.name.endswith(".in") and entry.is_file()
        )
    with open(os.path.join(input_dir, name), "rb") as source:
        data = source.read()
    if b"\r" in data:
        data = data.replace(b"\r", b"")
    answers = [
        str(shortest_path(maze))
        for maze in data.rstrip(b"\n").split(b"\n\n")
    ]
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, name[:-3] + ".out"), "wb") as target:
        target.write(("\n".join(answers) + "\n").encode("ascii"))


if __name__ == "__main__":
    main()
