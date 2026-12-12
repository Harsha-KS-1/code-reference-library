from fractions import Fraction
import sys


def ceil_fraction(val: Fraction) -> int:
    return -((-val.numerator) // val.denominator)


def solve() -> None:
    tokens = sys.stdin.read().strip().split()
    if not tokens:
        return

    it = iter(tokens)
    cap_int = int(next(it))
    w_int = int(next(it))
    h_int = int(next(it))
    n_inlets = int(next(it))
    m_outlets = int(next(it))

    inlet_init: list[int] = []
    inlet_sched: list[dict[int, int]] = []
    breakpoints = {0, h_int}

    for _ in range(n_inlets):
        p_rate = int(next(it))
        k_changes = int(next(it))
        sched: dict[int, int] = {}
        for _ in range(k_changes):
            t_chg = int(next(it))
            r_rate = int(next(it))
            if 0 <= t_chg <= h_int:
                sched[t_chg] = r_rate
                breakpoints.add(t_chg)
        inlet_init.append(p_rate)
        inlet_sched.append(sched)

    outlet_init: list[int] = []
    outlet_sched: list[dict[int, int]] = []

    for _ in range(m_outlets):
        q_rate = int(next(it))
        j_changes = int(next(it))
        sched = {}
        for _ in range(j_changes):
            u_chg = int(next(it))
            s_rate = int(next(it))
            if 0 <= u_chg <= h_int:
                sched[u_chg] = s_rate
                breakpoints.add(u_chg)
        outlet_init.append(q_rate)
        outlet_sched.append(sched)

    cur_inlet = inlet_init[:]
    cur_outlet = outlet_init[:]
    sorted_times = sorted(breakpoints)

    capacity = Fraction(cap_int, 1)
    level = Fraction(w_int, 1)
    overflow = Fraction(0, 1)

    first_empty: Fraction | None = Fraction(0, 1) if level == 0 else None
    first_full: Fraction | None = Fraction(0, 1) if level == capacity else None

    for idx in range(len(sorted_times) - 1):
        t0 = sorted_times[idx]
        t1 = sorted_times[idx + 1]

        for i in range(n_inlets):
            if t0 in inlet_sched[i]:
                cur_inlet[i] = inlet_sched[i][t0]
        for j in range(m_outlets):
            if t0 in outlet_sched[j]:
                cur_outlet[j] = outlet_sched[j][t0]

        net = Fraction(sum(cur_inlet) - sum(cur_outlet), 1)
        dt = Fraction(t1 - t0, 1)
        t0_frac = Fraction(t0, 1)

        if net < 0:
            if level > 0:
                end_level = level + net * dt
                if end_level <= 0:
                    hit_time = t0_frac + level / (-net)
                    if first_empty is None or hit_time < first_empty:
                        first_empty = hit_time
                    level = Fraction(0, 1)
                else:
                    level = end_level
            elif first_empty is None:
                first_empty = t0_frac
        elif net > 0:
            if level == capacity:
                if first_full is None:
                    first_full = t0_frac
                overflow += net * dt
            else:
                end_level = level + net * dt
                if end_level >= capacity:
                    needed = capacity - level
                    hit_time = t0_frac + needed / net
                    if first_full is None or hit_time < first_full:
                        first_full = hit_time
                    rem_dt = Fraction(t1, 1) - hit_time
                    overflow += net * rem_dt
                    level = capacity
                else:
                    level = end_level
        else:
            if level == 0 and first_empty is None:
                first_empty = t0_frac
            if level == capacity and first_full is None:
                first_full = t0_frac

    last_t = sorted_times[-1]
    for i in range(n_inlets):
        if last_t in inlet_sched[i]:
            cur_inlet[i] = inlet_sched[i][last_t]
    for j in range(m_outlets):
        if last_t in outlet_sched[j]:
            cur_outlet[j] = outlet_sched[j][last_t]

    if level == 0 and first_empty is None:
        first_empty = Fraction(last_t, 1)
    if level == capacity and first_full is None:
        first_full = Fraction(last_t, 1)

    out_empty = -1 if first_empty is None else ceil_fraction(first_empty)
    out_full = -1 if first_full is None else ceil_fraction(first_full)
    out_overflow = 0 if overflow == 0 else ceil_fraction(overflow)

    sys.stdout.write(f"{out_empty}\n{out_full}\n{out_overflow}")


if __name__ == "__main__":
    solve()
