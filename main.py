import os
import sys

# Translation table: '#' -> 1 (blocked), every other byte -> 0.
_BLOCKED = bytes(1 if i == 35 else 0 for i in range(256))
# '#' -> '0', every other byte -> '1' (for building bit masks).
_TO_BIT = bytes(48 if i == 35 else 49 for i in range(256))
# State byte 0/1 -> character '0'/'1', and back again.
_STATE_BIT = bytes(49 if i == 1 else 48 for i in range(256))
_BIT_STATE = bytes(1 if i == 49 else 0 for i in range(256))


def _cell_finish(visited, frontier, depth, goal, w, n):
    """Plain level-by-level search, resuming from a bit-mask state."""
    seen = bytearray(format(visited, "b").zfill(n).encode().translate(_BIT_STATE))
    front = []
    while frontier:
        low = frontier & -frontier
        front.append(n - low.bit_length())
        frontier ^= low
    while front:
        depth += 1
        nxt = []
        append = nxt.append
        for cell in front:
            nb = cell - 1
            if not seen[nb]:
                if nb == goal:
                    return depth
                seen[nb] = 1
                append(nb)
            nb = cell + 1
            if not seen[nb]:
                if nb == goal:
                    return depth
                seen[nb] = 1
                append(nb)
            nb = cell - w
            if not seen[nb]:
                if nb == goal:
                    return depth
                seen[nb] = 1
                append(nb)
            nb = cell + w
            if not seen[nb]:
                if nb == goal:
                    return depth
                seen[nb] = 1
                append(nb)
        front = nxt
    return -1


def _bitset_finish(grid, seen_a, front_a, depth, goal, w):
    """Expand the frontier with big-integer shifts.

    Cell i of the padded grid is bit (n - 1 - i) of each mask, so the
    four neighbours of a frontier are its shifts by 1 and by w.  This
    wins when the frontier is wide; if it later narrows to a corridor,
    control returns to the per-cell search.
    """
    n = len(grid)
    open_mask = int(bytes(grid).translate(_TO_BIT), 2)
    visited = int(bytes(seen_a).translate(_STATE_BIT), 2)
    marks = bytearray(n)
    for cell in front_a:
        marks[cell] = 1
    frontier = int(bytes(marks).translate(_STATE_BIT), 2)
    goal_bit = 1 << (n - 1 - goal)
    steps = 0
    while frontier:
        if frontier & goal_bit:
            return depth
        frontier = ((frontier << 1) | (frontier >> 1)
                    | (frontier << w) | (frontier >> w)) & open_mask & ~visited
        visited |= frontier
        depth += 1
        steps += 1
        if steps & 15 == 0 and frontier and frontier.bit_count() < 8:
            return _cell_finish(visited, frontier, depth, goal, w, n)
    return -1


def solve_maze(rows, r, c):
    """Shortest 4-directional distance between S and E, or -1."""
    w = c + 2
    n = w * (r + 2)

    # Padded flat grid: a wall border removes all bounds checks in BFS.
    grid = bytearray(b"#" * n)
    pos = w + 1
    for row in rows:
        grid[pos:pos + c] = row[:c]
        pos += w

    start = grid.find(83)   # 'S'
    goal = grid.find(69)    # 'E'
    if start < 0 or goal < 0:
        return -1

    blocked = bytes(grid).translate(_BLOCKED)

    # Two searches, one from each end, always growing the smaller frontier.
    seen_a = bytearray(blocked)
    seen_b = bytearray(blocked)
    dist_a = [-1] * n
    dist_b = [-1] * n
    seen_a[start] = 1
    seen_b[goal] = 1
    dist_a[start] = 0
    dist_b[goal] = 0
    front_a = [start]
    front_b = [goal]
    depth_a = 0
    depth_b = 0

    while front_a and front_b:
        # A wide frontier means open ground: bit-parallel expansion
        # beats visiting cells one by one from here on.
        if len(front_a) >= 32 and n >= 1024:
            return _bitset_finish(grid, seen_a, front_a, depth_a, goal, w)
        if len(front_a) <= len(front_b):
            depth_a += 1
            nxt = []
            append = nxt.append
            seen = seen_a
            dist = dist_a
            other = dist_b
            for cell in front_a:
                nb = cell - 1
                if not seen[nb]:
                    if other[nb] >= 0:
                        return depth_a + other[nb]
                    seen[nb] = 1
                    dist[nb] = depth_a
                    append(nb)
                nb = cell + 1
                if not seen[nb]:
                    if other[nb] >= 0:
                        return depth_a + other[nb]
                    seen[nb] = 1
                    dist[nb] = depth_a
                    append(nb)
                nb = cell - w
                if not seen[nb]:
                    if other[nb] >= 0:
                        return depth_a + other[nb]
                    seen[nb] = 1
                    dist[nb] = depth_a
                    append(nb)
                nb = cell + w
                if not seen[nb]:
                    if other[nb] >= 0:
                        return depth_a + other[nb]
                    seen[nb] = 1
                    dist[nb] = depth_a
                    append(nb)
            front_a = nxt
        else:
            depth_b += 1
            nxt = []
            append = nxt.append
            seen = seen_b
            dist = dist_b
            other = dist_a
            for cell in front_b:
                nb = cell - 1
                if not seen[nb]:
                    if other[nb] >= 0:
                        return depth_b + other[nb]
                    seen[nb] = 1
                    dist[nb] = depth_b
                    append(nb)
                nb = cell + 1
                if not seen[nb]:
                    if other[nb] >= 0:
                        return depth_b + other[nb]
                    seen[nb] = 1
                    dist[nb] = depth_b
                    append(nb)
                nb = cell - w
                if not seen[nb]:
                    if other[nb] >= 0:
                        return depth_b + other[nb]
                    seen[nb] = 1
                    dist[nb] = depth_b
                    append(nb)
                nb = cell + w
                if not seen[nb]:
                    if other[nb] >= 0:
                        return depth_b + other[nb]
                    seen[nb] = 1
                    dist[nb] = depth_b
                    append(nb)
            front_b = nxt
    return -1


def solve(data):
    lines = data.splitlines()
    if not lines:
        return b""
    total = int(lines[0])
    idx = 1
    out = []
    append = out.append
    for _ in range(total):
        while idx < len(lines) and not lines[idx].strip():
            idx += 1
        if idx >= len(lines):
            break
        head = lines[idx].split()
        idx += 1
        r = int(head[0])
        c = int(head[1])
        rows = lines[idx:idx + r]
        idx += r
        append(str(solve_maze(rows, r, c)))
    return ("\n".join(out) + "\n").encode() if out else b""


def main():
    if os.path.isdir("/input"):
        names = [name for name in os.listdir("/input") if name.endswith(".in")]
        if names:
            os.makedirs("/output", exist_ok=True)
            for name in names:
                with open(os.path.join("/input", name), "rb") as fh:
                    result = solve(fh.read())
                out_name = name[:-3] + ".out"
                with open(os.path.join("/output", out_name), "wb") as fh:
                    fh.write(result)
            return
    sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
