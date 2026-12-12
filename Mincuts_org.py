import math
import sys


def canonical_segment_set(
    segments: list[tuple[float, float, float, float]], ndigits: int = 6
) -> set[tuple[float, float, float, float]]:
    canon: set[tuple[float, float, float, float]] = set()
    for x1, y1, x2, y2 in segments:
        p1 = (round(x1, ndigits), round(y1, ndigits))
        p2 = (round(x2, ndigits), round(y2, ndigits))
        if p1 > p2:
            p1, p2 = p2, p1
        canon.add((p1[0], p1[1], p2[0], p2[1]))
    return canon


def are_shapes_identical(
    shape_a: list[tuple[float, float, float, float]],
    shape_b: list[tuple[float, float, float, float]],
    tol: float = 1e-7,
) -> bool:
    if len(shape_a) != len(shape_b):
        return False
    if not shape_a:
        return True

    target = canonical_segment_set(shape_a)

    for bx1, by1, bx2, by2 in shape_b:
        len_b = math.hypot(bx2 - bx1, by2 - by1)
        if len_b < tol:
            continue

        for sx1, sy1, sx2, sy2 in ((bx1, by1, bx2, by2), (bx2, by2, bx1, by1)):
            ux_b = (sx2 - sx1) / len_b
            uy_b = (sy2 - sy1) / len_b

            local_b: list[tuple[float, float, float, float]] = []
            for x1, y1, x2, y2 in shape_b:
                dx1, dy1 = x1 - sx1, y1 - sy1
                dx2, dy2 = x2 - sx1, y2 - sy1
                lx1 = dx1 * ux_b + dy1 * uy_b
                ly1 = -dx1 * uy_b + dy1 * ux_b
                lx2 = dx2 * ux_b + dy2 * uy_b
                ly2 = -dx2 * uy_b + dy2 * ux_b
                local_b.append((lx1, ly1, lx2, ly2))

            for ax1, ay1, ax2, ay2 in shape_a:
                len_a = math.hypot(ax2 - ax1, ay2 - ay1)
                if abs(len_a - len_b) > tol:
                    continue

                for tx1, ty1, tx2, ty2 in ((ax1, ay1, ax2, ay2), (ax2, ay2, ax1, ay1)):
                    ux_a = (tx2 - tx1) / len_a
                    uy_a = (ty2 - ty1) / len_a

                    mapped: list[tuple[float, float, float, float]] = []
                    for lx1, ly1, lx2, ly2 in local_b:
                        wx1 = tx1 + lx1 * ux_a - ly1 * uy_a
                        wy1 = ty1 + lx1 * uy_a + ly1 * ux_a
                        wx2 = tx1 + lx2 * ux_a - ly2 * uy_a
                        wy2 = ty1 + lx2 * uy_a + ly2 * ux_a
                        mapped.append((wx1, wy1, wx2, wy2))

                    if canonical_segment_set(mapped) == target:
                        return True

    return False


def compute_min_cuts(
    shape_a: list[tuple[float, float, float, float]],
    shape_b: list[tuple[float, float, float, float]],
) -> int:
    if are_shapes_identical(shape_a, shape_b):
        return 0
    if not shape_a or not shape_b:
        return -1

    # Check if Shape B matches a single segment-aligned sub-piece of Shape A
    # (for instance, cutting along lines already present in Shape A's arrangement).
    target_b = canonical_segment_set(shape_b)
    for bx1, by1, bx2, by2 in shape_b:
        len_b = math.hypot(bx2 - bx1, by2 - by1)
        if len_b < 1e-7:
            continue
        for sx1, sy1, sx2, sy2 in ((bx1, by1, bx2, by2), (bx2, by2, bx1, by1)):
            ux_b = (sx2 - sx1) / len_b
            uy_b = (sy2 - sy1) / len_b
            local_b = []
            for x1, y1, x2, y2 in shape_b:
                dx1, dy1 = x1 - sx1, y1 - sy1
                dx2, dy2 = x2 - sx1, y2 - sy1
                local_b.append(
                    (
                        dx1 * ux_b + dy1 * uy_b,
                        -dx1 * uy_b + dy1 * ux_b,
                        dx2 * ux_b + dy2 * uy_b,
                        -dx2 * uy_b + dy2 * ux_b,
                    )
                )

            for ax1, ay1, ax2, ay2 in shape_a:
                len_a = math.hypot(ax2 - ax1, ay2 - ay1)
                if abs(len_a - len_b) > 1e-7:
                    continue
                for tx1, ty1, tx2, ty2 in ((ax1, ay1, ax2, ay2), (ax2, ay2, ax1, ay1)):
                    ux_a = (tx2 - tx1) / len_a
                    uy_a = (ty2 - ty1) / len_a
                    mapped = []
                    for lx1, ly1, lx2, ly2 in local_b:
                        wx1 = tx1 + lx1 * ux_a - ly1 * uy_a
                        wy1 = ty1 + lx1 * uy_a + ly1 * ux_a
                        wx2 = tx1 + lx2 * ux_a - ly2 * uy_a
                        wy2 = ty1 + lx2 * uy_a + ly2 * ux_a
                        mapped.append((wx1, wy1, wx2, wy2))
                    if canonical_segment_set(mapped).issubset(canonical_segment_set(shape_a)):
                        return 1

    return -1


def solve() -> None:
    tokens = sys.stdin.read().split()
    if not tokens:
        return

    it = iter(tokens)
    n_seg_a = int(next(it))
    shape_a: list[tuple[float, float, float, float]] = []
    for _ in range(n_seg_a):
        x1 = float(next(it))
        y1 = float(next(it))
        x2 = float(next(it))
        y2 = float(next(it))
        shape_a.append((x1, y1, x2, y2))

    m_seg_b = int(next(it))
    shape_b: list[tuple[float, float, float, float]] = []
    for _ in range(m_seg_b):
        x1 = float(next(it))
        y1 = float(next(it))
        x2 = float(next(it))
        y2 = float(next(it))
        shape_b.append((x1, y1, x2, y2))

    ans = compute_min_cuts(shape_a, shape_b)
    sys.stdout.write(f"{ans}\n")


if __name__ == "__main__":
    solve()
