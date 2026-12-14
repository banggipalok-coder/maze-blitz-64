import os

_TABLE = bytes.maketrans(b"#.SE", b"0111")
_STATE_TABLE = bytes.maketrans(b"01", b"\x00\x01")


def solve_one(grid, rows, cols):
    width = cols + 2
    border = b"0" * width
    table = _TABLE
    parts = [border]
    append = parts.append
    for row in grid:
        append(b"0" + row.translate(table) + b"0")
    append(border)
    bits = b"".join(parts)
    open_mask = int(bits, 2)
    total = len(bits)
    flat = b"".join(grid)
    s_flat = flat.find(b"S")
    e_flat = flat.find(b"E")
    if s_flat < 0 or e_flat < 0:
        return -1
    s_row, s_col = divmod(s_flat, cols)
    e_row, e_col = divmod(e_flat, cols)
    s_pos = (s_row + 1) * width + s_col + 1
    e_pos = (e_row + 1) * width + e_col + 1
    frontier = 1 << (total - 1 - s_pos)
    goal_bit = 1 << (total - 1 - e_pos)
    remaining = open_mask ^ frontier
    w = width
    dist = 0
    while True:
        f = frontier
        frontier = ((f << 1) | (f >> 1) | (f << w) | (f >> w)) & remaining
        if not frontier:
            return -1
        dist += 1
        if frontier & goal_bit:
            return dist
        remaining ^= frontier
        if dist >= 32 and frontier.bit_count() <= 6:
            break
    state = bytearray(format(remaining, f"0{total}b").encode().translate(_STATE_TABLE))
    queue = []
    append_q = queue.append
    f = frontier
    while f:
        lsb = f & -f
        append_q(total - lsb.bit_length())
        f ^= lsb
    head = 0
    goal = e_pos
    while head < len(queue):
        level_end = len(queue)
        dist += 1
        while head < level_end:
            p = queue[head]
            head += 1
            q = p - 1
            if state[q]:
                if q == goal:
                    return dist
                state[q] = 0
                append_q(q)
            q = p + 1
            if state[q]:
                if q == goal:
                    return dist
                state[q] = 0
                append_q(q)
            q = p - w
            if state[q]:
                if q == goal:
                    return dist
                state[q] = 0
                append_q(q)
            q = p + w
            if state[q]:
                if q == goal:
                    return dist
                state[q] = 0
                append_q(q)
    return -1


def solve_bytes(data):
    tokens = data.split()
    if not tokens:
        return b""
    to_int = int
    solve = solve_one
    t = to_int(tokens[0])
    idx = 1
    n_tokens = len(tokens)
    answers = []
    append = answers.append
    for _ in range(t):
        if idx + 1 >= n_tokens:
            break
        rows = to_int(tokens[idx])
        cols = to_int(tokens[idx + 1])
        idx += 2
        grid = tokens[idx:idx + rows]
        idx += rows
        append(str(solve(grid, rows, cols)))
    return "\n".join(answers).encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    join_path = os.path.join
    try:
        entries = list(os.scandir(in_dir))
    except OSError:
        return
    for entry in entries:
        name = entry.name
        if not name.endswith(".in"):
            continue
        if not entry.is_file():
            continue
        with open(entry.path, "rb") as fh:
            data = fh.read()
        payload = solve_bytes(data)
        out_path = join_path(out_dir, name[:-3] + ".out")
        with open(out_path, "wb") as fh:
            fh.write(payload)


if __name__ == "__main__":
    main()
