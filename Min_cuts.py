import math
import sys

TOL = 1e-5


def merge_collinear(
    segs: list[tuple[float, float, float, float]], tol: float = TOL
) -> list[tuple[float, float, float, float]]:
    # Remove zero-length segments
    clean: list[tuple[float, float, float, float]] = []
    for x1, y1, x2, y2 in segs:
        if math.hypot(x2 - x1, y2 - y1) > tol:
            if (x1, y1) > (x2, y2):
                x1, y1, x2, y2 = x2, y2, x1, y1
            clean.append((x1, y1, x2, y2))

    # Merge overlapping or touching collinear segments
    changed = True
    while changed:
        changed = False
        n = len(clean)
        for i in range(n):
            ax1, ay1, ax2, ay2 = clean[i]
            da_x, da_y = ax2 - ax1, ay2 - ay1
            la = math.hypot(da_x, da_y)
            ux, uy = da_x / la, da_y / la

            for j in range(i + 1, n):
                bx1, by1, bx2, by2 = clean[j]
                # Check if both endpoints of B lie on the infinite line of A
                cross1 = abs((bx1 - ax1) * uy - (by1 - ay1) * ux)
                cross2 = abs((bx2 - ax1) * uy - (by2 - ay1) * ux)
                if cross1 <= tol and cross2 <= tol:
                    # Project onto A's direction
                    p_a1, p_a2 = 0.0, la
                    p_b1 = (bx1 - ax1) * ux + (by1 - ay1) * uy
                    p_b2 = (bx2 - ax1) * ux + (by2 - ay1) * uy
                    if p_b1 > p_b2:
                        p_b1, p_b2 = p_b2, p_b1

                    # Check overlap or touch
                    if max(p_a1, p_b1) <= min(p_a2, p_b2) + tol:
                        lo = min(p_a1, p_b1)
                        hi = max(p_a2, p_b2)
                        nx1, ny1 = ax1 + lo * ux, ay1 + lo * uy
                        nx2, ny2 = ax1 + hi * ux, ay1 + hi * uy
                        if (nx1, ny1) > (nx2, ny2):
                            nx1, ny1, nx2, ny2 = nx2, ny2, nx1, ny1
                        clean[i] = (nx1, ny1, nx2, ny2)
                        clean.pop(j)
                        changed = True
                        break
            if changed:
                break

    return clean


def transform_point(
    px: float,
    py: float,
    ox: float,
    oy: float,
    ux: float,
    uy: float,
    reflect: bool = False,
) -> tuple[float, float]:
    dx = px - ox
    dy = py - oy
    lx = dx * ux + dy * uy
    ly = -dx * uy + dy * ux
    if reflect:
        ly = -ly
    return lx, ly


def inv_transform_point(
    lx: float, ly: float, ox: float, oy: float, ux: float, uy: float
) -> tuple[float, float]:
    return ox + lx * ux - ly * uy, oy + lx * uy + ly * ux


def segments_match(
    mapped: list[tuple[float, float, float, float]],
    target: list[tuple[float, float, float, float]],
    tol: float = TOL,
) -> bool:
    used = [False] * len(target)
    for mx1, my1, mx2, my2 in mapped:
        found = False
        for j, (tx1, ty1, tx2, ty2) in enumerate(target):
            if used[j]:
                continue
            same_dir = (
                math.hypot(mx1 - tx1, my1 - ty1) <= tol
                and math.hypot(mx2 - tx2, my2 - ty2) <= tol
            )
            rev_dir = (
                math.hypot(mx1 - tx2, my1 - ty2) <= tol
                and math.hypot(mx2 - tx1, my2 - ty1) <= tol
            )
            if same_dir or rev_dir:
                used[j] = True
                found = True
                break
        if not found:
            return False
    return True


def shapes_congruent(
    segs_a: list[tuple[float, float, float, float]],
    segs_b: list[tuple[float, float, float, float]],
    tol: float = TOL,
) -> bool:
    norm_a = merge_collinear(segs_a, tol)
    norm_b = merge_collinear(segs_b, tol)

    if len(norm_a) != len(norm_b):
        return False
    if not norm_a:
        return True

    # Sort by length descending so the longest segment anchors the alignment
    norm_a.sort(key=lambda s: math.hypot(s[2] - s[0], s[3] - s[1]), reverse=True)
    norm_b.sort(key=lambda s: math.hypot(s[2] - s[0], s[3] - s[1]), reverse=True)

    bx1, by1, bx2, by2 = norm_b[0]
    lb = math.hypot(bx2 - bx1, by2 - by1)

    for ax1, ay1, ax2, ay2 in norm_a:
        la = math.hypot(ax2 - ax1, ay2 - ay1)
        if abs(la - lb) > tol:
            continue

        for sx1, sy1, sx2, sy2 in ((bx1, by1, bx2, by2), (bx2, by2, bx1, by1)):
            ux_b = (sx2 - sx1) / lb
            uy_b = (sy2 - sy1) / lb

            for reflect in (False, True):
                local_b: list[tuple[float, float, float, float]] = []
                for x1, y1, x2, y2 in norm_b:
                    lx1, ly1 = transform_point(x1, y1, sx1, sy1, ux_b, uy_b, reflect)
                    lx2, ly2 = transform_point(x2, y2, sx1, sy1, ux_b, uy_b, reflect)
                    local_b.append((lx1, ly1, lx2, ly2))

                ux_a = (ax2 - ax1) / la
                uy_a = (ay2 - ay1) / la
                mapped: list[tuple[float, float, float, float]] = []
                for lx1, ly1, lx2, ly2 in local_b:
                    wx1, wy1 = inv_transform_point(lx1, ly1, ax1, ay1, ux_a, uy_a)
                    wx2, wy2 = inv_transform_point(lx2, ly2, ax1, ay1, ux_a, uy_a)
                    mapped.append((wx1, wy1, wx2, wy2))

                if segments_match(mapped, norm_a, tol):
                    return True

    return False


def solve() -> None:
    tokens = sys.stdin.read().split()
    if not tokens:
        return

    it = iter(tokens)
    n_a = int(next(it))
    segs_a: list[tuple[float, float, float, float]] = []
    for _ in range(n_a):
        x1 = float(next(it))
        y1 = float(next(it))
        x2 = float(next(it))
        y2 = float(next(it))
        segs_a.append((x1, y1, x2, y2))

    m_b = int(next(it))
    segs_b: list[tuple[float, float, float, float]] = []
    for _ in range(m_b):
        x1 = float(next(it))
        y1 = float(next(it))
        x2 = float(next(it))
        y2 = float(next(it))
        segs_b.append((x1, y1, x2, y2))

    if shapes_congruent(segs_a, segs_b):
        sys.stdout.write("0")
    else:
        sys.stdout.write("-1")


if __name__ == "__main__":
    solve()
