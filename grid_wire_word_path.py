from collections import deque
import sys


def is_upper(ch: str) -> bool:
    return "A" <= ch <= "Z"


def solve() -> None:
    lines = [line.rstrip("\r\n") for line in sys.stdin]
    non_empty = [ln for ln in lines if ln.strip() != ""]
    if not non_empty:
        return

    parts = non_empty[0].split()
    r_cnt = int(parts[0])
    c_cnt = int(parts[1])

    raw_rows = non_empty[1 : 1 + r_cnt]
    grid = [list(row.ljust(c_cnt, "."))[:c_cnt] for row in raw_rows]
    while len(grid) < r_cnt:
        grid.append(["."] * c_cnt)

    visited_hash = [[False] * c_cnt for _ in range(r_cnt)]
    blocks: list[dict] = []

    for r in range(r_cnt):
        for c in range(c_cnt):
            if grid[r][c] == "#" and not visited_hash[r][c]:
                q = deque([(r, c)])
                visited_hash[r][c] = True
                r0 = r1 = r
                c0 = c1 = c
                while q:
                    cr, cc = q.popleft()
                    if cr < r0:
                        r0 = cr
                    if cr > r1:
                        r1 = cr
                    if cc < c0:
                        c0 = cc
                    if cc > c1:
                        c1 = cc
                    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nr, nc = cr + dr, cc + dc
                        if (
                            0 <= nr < r_cnt
                            and 0 <= nc < c_cnt
                            and not visited_hash[nr][nc]
                            and grid[nr][nc] == "#"
                        ):
                            visited_hash[nr][nc] = True
                            q.append((nr, nc))

                if r1 - r0 + 1 >= 3 and c1 - c0 + 1 >= 3:
                    rect_ok = True
                    for cc in range(c0, c1 + 1):
                        if grid[r0][cc] != "#" or grid[r1][cc] != "#":
                            rect_ok = False
                            break
                    if rect_ok:
                        for rr in range(r0, r1 + 1):
                            if grid[rr][c0] != "#" or grid[rr][c1] != "#":
                                rect_ok = False
                                break
                    if rect_ok:
                        chars = []
                        for mr in range(r0 + 1, r1):
                            for cc in range(c0 + 1, c1):
                                if is_upper(grid[mr][cc]):
                                    chars.append(grid[mr][cc])
                        word = "".join(chars)
                        if word:
                            blocks.append(
                                {
                                    "id": len(blocks),
                                    "r0": r0,
                                    "r1": r1,
                                    "c0": c0,
                                    "c1": c1,
                                    "word": word,
                                }
                            )

    cell_to_block = [[-1] * c_cnt for _ in range(r_cnt)]
    start_id = -1
    stop_id = -1
    for b in blocks:
        for rr in range(b["r0"], b["r1"] + 1):
            for cc in range(b["c0"], b["c1"] + 1):
                cell_to_block[rr][cc] = b["id"]
        if b["word"] == "START":
            start_id = b["id"]
        elif b["word"] == "STOP":
            stop_id = b["id"]

    dirs = [(-1, 0), (0, 1), (1, 0), (0, -1)]
    adj: list[list[int]] = [[] for _ in range(len(blocks))]

    for b in blocks:
        bid = b["id"]
        seen_states: set[tuple[int, int, int]] = set()
        wq = deque()
        reached: set[int] = set()

        for rr in range(b["r0"], b["r1"] + 1):
            for cc in range(b["c0"], b["c1"] + 1):
                for d, (dr, dc) in enumerate(dirs):
                    nr, nc = rr + dr, cc + dc
                    if 0 <= nr < r_cnt and 0 <= nc < c_cnt and grid[nr][nc] == "*":
                        st = (nr, nc, d)
                        if st not in seen_states:
                            seen_states.add(st)
                            wq.append(st)

        while wq:
            cr, cc, in_d = wq.popleft()
            ch = grid[cr][cc]

            if ch == "~":
                out_dirs = [in_d]
            elif ch == "+":
                out_dirs = [0, 1, 2, 3]
            else:
                out_dirs = [d for d in (0, 1, 2, 3) if d != (in_d ^ 2)]

            for out_d in out_dirs:
                dr, dc = dirs[out_d]
                nr, nc = cr + dr, cc + dc
                if not (0 <= nr < r_cnt and 0 <= nc < c_cnt):
                    continue
                nbid = cell_to_block[nr][nc]
                if nbid != -1:
                    if nbid != bid:
                        reached.add(nbid)
                elif grid[nr][nc] in ("*", "+", "~"):
                    nst = (nr, nc, out_d)
                    if nst not in seen_states:
                        seen_states.add(nst)
                        wq.append(nst)

        adj[bid] = list(reached)

    parent = {start_id: -1}
    bq = deque([start_id])
    while bq:
        u = bq.popleft()
        if u == stop_id:
            break
        for v in adj[u]:
            if v not in parent:
                parent[v] = u
                bq.append(v)

    path: list[int] = []
    cur = stop_id
    while cur != -1 and cur in parent:
        path.append(cur)
        cur = parent[cur]
    path.reverse()

    intermediate_words = [blocks[i]["word"] for i in path[1:-1]]
    sys.stdout.write(" ".join(intermediate_words) + "\n")


if __name__ == "__main__":
    solve()
