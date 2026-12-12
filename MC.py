import math
import sys

Segment = tuple[float, float, float, float]
Point2D = tuple[float, float]


def normalize_segment(x1: float, y1: float, x2: float, y2: float, ndigits: int = 5) -> Segment:
    p1 = (round(x1, ndigits), round(y1, ndigits))
    p2 = (round(x2, ndigits), round(y2, ndigits))
    if p1 > p2:
        p1, p2 = p2, p1
    return (p1[0], p1[1], p2[0], p2[1])


def canonical_segment_set(segments: list[Segment], ndigits: int = 5) -> set[Segment]:
    return {normalize_segment(x1, y1, x2, y2, ndigits) for x1, y1, x2, y2 in segments}


def transform_segments(
    segments: list[Segment],
    origin_x: float,
    origin_y: float,
    ux: float,
    uy: float,
    reflect: bool = False,
) -> list[Segment]:
    transformed: list[Segment] = []
    for x1, y1, x2, y2 in segments:
        dx1, dy1 = x1 - origin_x, y1 - origin_y
        dx2, dy2 = x2 - origin_x, y2 - origin_y
        lx1 = dx1 * ux + dy1 * uy
        ly1 = -dx1 * uy + dy1 * ux
        lx2 = dx2 * ux + dy2 * uy
        ly2 = -dx2 * uy + dy2 * ux
        if reflect:
            ly1 = -ly1
            ly2 = -ly2
        transformed.append((lx1, ly1, lx2, ly2))
    return transformed


def map_local_to_world(
    local_segs: list[Segment],
    tx: float,
    ty: float,
    ux: float,
    uy: float,
) -> list[Segment]:
    mapped: list[Segment] = []
    for lx1, ly1, lx2, ly2 in local_segs:
        wx1 = tx + lx1 * ux - ly1 * uy
        wy1 = ty + lx1 * uy + ly1 * ux
        wx2 = tx + lx2 * ux - ly2 * uy
        wy2 = ty + lx2 * uy + ly2 * ux
        mapped.append((wx1, wy1, wx2, wy2))
    return mapped


def iter_rigid_mappings(
    shape_a: list[Segment],
    shape_b: list[Segment],
    tol: float = 1e-6,
):
    for bx1, by1, bx2, by2 in shape_b:
        len_b = math.hypot(bx2 - bx1, by2 - by1)
        if len_b < tol:
            continue

        for sx1, sy1, sx2, sy2 in ((bx1, by1, bx2, by2), (bx2, by2, bx1, by1)):
            ux_b = (sx2 - sx1) / len_b
            uy_b = (sy2 - sy1) / len_b
            for reflect in (False, True):
                local_b = transform_segments(shape_b, sx1, sy1, ux_b, uy_b, reflect=reflect)

                for ax1, ay1, ax2, ay2 in shape_a:
                    len_a = math.hypot(ax2 - ax1, ay2 - ay1)
                    if abs(len_a - len_b) > tol:
                        continue

                    for tx1, ty1, tx2, ty2 in ((ax1, ay1, ax2, ay2), (ax2, ay2, ax1, ay1)):
                        ux_a = (tx2 - tx1) / len_a
                        uy_a = (ty2 - ty1) / len_a
                        yield map_local_to_world(local_b, tx1, ty1, ux_a, uy_a)


def are_shapes_identical(
    shape_a: list[Segment],
    shape_b: list[Segment],
    tol: float = 1e-6,
) -> bool:
    if len(shape_a) != len(shape_b):
        return False
    if not shape_a:
        return True

    target_a = canonical_segment_set(shape_a)
    for mapped in iter_rigid_mappings(shape_a, shape_b, tol=tol):
        if canonical_segment_set(mapped) == target_a:
            return True
    return False


def _seg_intersection(p1: Point2D, p2: Point2D, p3: Point2D, p4: Point2D, eps: float = 1e-9) -> Point2D | None:
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(denom) < eps:
        return None
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
    u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / denom
    if -1e-7 <= t <= 1.0 + 1e-7 and -1e-7 <= u <= 1.0 + 1e-7:
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    return None


def split_segments_at_intersections(segments: list[Segment]) -> list[Segment]:
    split_edges: list[Segment] = []
    for idx, (x1, y1, x2, y2) in enumerate(segments):
        pts: list[Point2D] = [(x1, y1), (x2, y2)]
        for jdx, (ox1, oy1, ox2, oy2) in enumerate(segments):
            if idx == jdx:
                continue
            pts.append((ox1, oy1))
            pts.append((ox2, oy2))
            ip = _seg_intersection((x1, y1), (x2, y2), (ox1, oy1), (ox2, oy2))
            if ip is not None:
                pts.append(ip)

        dx, dy = x2 - x1, y2 - y1
        len_sq = dx * dx + dy * dy
        if len_sq < 1e-12:
            continue

        projected: list[tuple[float, float, float]] = []
        for px, py in pts:
            t = ((px - x1) * dx + (py - y1) * dy) / len_sq
            if -1e-5 <= t <= 1.0 + 1e-5:
                clamped_t = max(0.0, min(1.0, t))
                proj_x = x1 + clamped_t * dx
                proj_y = y1 + clamped_t * dy
                if math.hypot(px - proj_x, py - proj_y) < 1e-4:
                    projected.append((clamped_t, proj_x, proj_y))

        projected.sort(key=lambda item: item[0])
        dedup: list[Point2D] = []
        for _, px, py in projected:
            if not dedup or math.hypot(px - dedup[-1][0], py - dedup[-1][1]) > 1e-5:
                dedup.append((px, py))

        for k in range(len(dedup) - 1):
            a, b = dedup[k], dedup[k + 1]
            if math.hypot(a[0] - b[0], a[1] - b[1]) > 1e-5:
                split_edges.append((a[0], a[1], b[0], b[1]))

    unique_edges: list[Segment] = []
    seen: set[tuple[Point2D, Point2D]] = set()
    for x1, y1, x2, y2 in split_edges:
        p1 = (round(x1, 5), round(y1, 5))
        p2 = (round(x2, 5), round(y2, 5))
        if p1 == p2:
            continue
        key = (p1, p2) if p1 < p2 else (p2, p1)
        if key not in seen:
            seen.add(key)
            unique_edges.append((x1, y1, x2, y2))
    return unique_edges


def polygon_area(pts: list[Point2D]) -> float:
    n = len(pts)
    if n < 3:
        return 0.0
    acc = 0.0
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        acc += x1 * y2 - x2 * y1
    return 0.5 * acc


def extract_bounded_faces(segments: list[Segment]) -> list[tuple[float, list[Point2D]]]:
    edges = split_segments_at_intersections(segments)
    adj: dict[Point2D, list[int]] = {}
    half_edges: list[tuple[Point2D, Point2D, float, float, float, float]] = []

    def vkey(x: float, y: float) -> Point2D:
        return (round(x, 5), round(y, 5))

    for x1, y1, x2, y2 in edges:
        u = vkey(x1, y1)
        v = vkey(x2, y2)
        if u == v:
            continue
        eid1 = len(half_edges)
        half_edges.append((u, v, x1, y1, x2, y2))
        adj.setdefault(u, []).append(eid1)

        eid2 = len(half_edges)
        half_edges.append((v, u, x2, y2, x1, y1))
        adj.setdefault(v, []).append(eid2)

    for eids in adj.values():
        eids.sort(key=lambda eid: math.atan2(half_edges[eid][5] - half_edges[eid][3], half_edges[eid][4] - half_edges[eid][2]))

    pos_in_adj: dict[int, int] = {}
    for eids in adj.values():
        for idx, eid in enumerate(eids):
            pos_in_adj[eid] = idx

    visited = [False] * len(half_edges)
    faces: list[tuple[float, list[Point2D]]] = []

    for start_eid in range(len(half_edges)):
        if visited[start_eid]:
            continue
        curr = start_eid
        poly_pts: list[Point2D] = []
        while not visited[curr]:
            visited[curr] = True
            _, _, x1, y1, _, _ = half_edges[curr]
            poly_pts.append((x1, y1))
            twin = curr ^ 1
            v = half_edges[curr][1]
            out_list = adj[v]
            prev_idx = (pos_in_adj[twin] - 1) % len(out_list)
            curr = out_list[prev_idx]
            if curr == start_eid:
                break

        signed = polygon_area(poly_pts)
        if signed > 1e-5:
            faces.append((signed, poly_pts))

    return faces


def _point_in_poly(px: float, py: float, poly: list[Point2D]) -> bool:
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if ((y1 > py) != (y2 > py)) and (px < (x2 - x1) * (py - y1) / ((y2 - y1) or 1e-12) + x1):
            inside = not inside
    return inside


def _collect_cut_lines_for_poly(
    poly: list[Point2D],
    all_faces: list[tuple[float, list[Point2D]]],
    cut_lines: set[tuple[float, float, float]],
    tol: float = 1e-6,
) -> None:
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        if length < tol:
            continue

        a = -dy / length
        b = dx / length
        c = -(a * x1 + b * y1)
        if a < -tol or (abs(a) <= tol and b < -tol):
            a, b, c = -a, -b, -c

        mx, my = (x1 + x2) * 0.5, (y1 + y2) * 0.5
        p_plus = (mx + a * 1e-3, my + b * 1e-3)
        p_minus = (mx - a * 1e-3, my - b * 1e-3)

        other_pt = p_minus if _point_in_poly(p_plus[0], p_plus[1], poly) else p_plus

        for _, f_poly in all_faces:
            if f_poly == poly:
                continue
            if _point_in_poly(other_pt[0], other_pt[1], f_poly):
                cut_lines.add((round(a, 5), round(b, 5), round(c, 5)))
                break


def compute_min_cuts(shape_a: list[Segment], shape_b: list[Segment]) -> int:
    if are_shapes_identical(shape_a, shape_b):
        return 0
    if not shape_a or not shape_b:
        return -1

    split_a = split_segments_at_intersections(shape_a)
    canon_split_a = canonical_segment_set(split_a)
    faces_a = extract_bounded_faces(shape_a)
    faces_b = extract_bounded_faces(shape_b)

    if faces_a and faces_b:
        target_area = sum(area for area, _ in faces_b)
        best_cuts: int | None = None

        for mapped in iter_rigid_mappings(split_a, shape_b):
            mapped_split = split_segments_at_intersections(mapped)
            if not canonical_segment_set(mapped_split).issubset(canon_split_a):
                continue

            mapped_faces = extract_bounded_faces(mapped)
            if not mapped_faces:
                continue
            mapped_area = sum(area for area, _ in mapped_faces)
            if abs(mapped_area - target_area) > 1e-3:
                continue

            cut_lines: set[tuple[float, float, float]] = set()
            for _, m_poly in mapped_faces:
                _collect_cut_lines_for_poly(m_poly, faces_a, cut_lines)

            cuts = len(cut_lines) if cut_lines else 1
            if best_cuts is None or cuts < best_cuts:
                best_cuts = cuts

        if best_cuts is not None:
            return best_cuts

    for mapped in iter_rigid_mappings(split_a, shape_b):
        mapped_split = split_segments_at_intersections(mapped)
        if canonical_segment_set(mapped_split).issubset(canon_split_a):
            return 1

    return -1


def solve() -> None:
    tokens = sys.stdin.read().split()
    if not tokens:
        return

    it = iter(tokens)
    n_seg_a = int(next(it))
    shape_a: list[Segment] = []
    for _ in range(n_seg_a):
        x1 = float(next(it))
        y1 = float(next(it))
        x2 = float(next(it))
        y2 = float(next(it))
        shape_a.append((x1, y1, x2, y2))

    m_seg_b = int(next(it))
    shape_b: list[Segment] = []
    for _ in range(m_seg_b):
        x1 = float(next(it))
        y1 = float(next(it))
        x2 = float(next(it))
        y2 = float(next(it))
        shape_b.append((x1, y1, x2, y2))

    ans = compute_min_cuts(shape_a, shape_b)
    sys.stdout.write(f"{ans}")


if __name__ == "__main__":
    solve()
