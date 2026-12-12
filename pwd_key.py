import sys

MIRROR_MAP: dict[str, str] = {
    "b": "d",
    "d": "b",
    "p": "q",
    "q": "p",
    "P": "q",
}
for _ch in "AHIMOTUVWYovwx":
    MIRROR_MAP[_ch] = _ch

WATER_MAP: dict[str, str] = {
    "b": "P",
    "P": "b",
    "d": "q",
    "q": "d",
    "M": "W",
    "W": "M",
    "p": "b",
}
for _ch in "BCDEHIKOXcox":
    WATER_MAP[_ch] = _ch


def solve() -> None:
    tokens = sys.stdin.read().split()
    if len(tokens) < 3:
        return

    rows = int(tokens[0])
    cols = int(tokens[1])
    needed_vals = rows * cols
    ascii_vals = [int(x) for x in tokens[2 : 2 + needed_vals]]
    ops = tokens[2 + needed_vals].strip().upper()

    k = len(ops)
    if k == 0:
        sys.stdout.write("0")
        return

    total_score = 0
    for r in range(rows):
        for c in range(cols):
            ch = chr(ascii_vals[r * cols + c])
            start_idx = (r + c) % k
            alive = True

            for step in range(k):
                op = ops[(start_idx + step) % k]
                if op == "M":
                    nxt = MIRROR_MAP.get(ch)
                elif op == "W":
                    nxt = WATER_MAP.get(ch)
                else:
                    nxt = None

                if nxt is None:
                    alive = False
                    break
                ch = nxt

            if alive:
                total_score += ord(ch)

    sys.stdout.write(f"{total_score}")


if __name__ == "__main__":
    solve()
