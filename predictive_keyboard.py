import sys


def solve() -> None:
    tokens = sys.stdin.read().split()
    if not tokens:
        return

    it = iter(tokens)
    n_words = int(next(it))
    p_pairs = int(next(it))
    t_triplets = int(next(it))
    q_ops = int(next(it))
    k_limit = int(next(it))
    b_bonus = int(next(it))

    words: list[str] = []
    freq: dict[str, int] = {}
    selected: dict[str, int] = {}

    for _ in range(n_words):
        w = next(it)
        f = int(next(it))
        words.append(w)
        freq[w] = f
        selected[w] = 0

    pair_weights: dict[str, int] = {}
    for _ in range(p_pairs):
        c1 = next(it)
        c2 = next(it)
        wt = int(next(it))
        key = c1 + c2
        pair_weights[key] = pair_weights.get(key, 0) + wt

    triplet_weights: dict[str, int] = {}
    for _ in range(t_triplets):
        c1 = next(it)
        c2 = next(it)
        c3 = next(it)
        wt = int(next(it))
        key = c1 + c2 + c3
        triplet_weights[key] = triplet_weights.get(key, 0) + wt

    trans_score: dict[str, int] = {}
    for w in words:
        p_sum = 0
        for i in range(len(w) - 1):
            p_sum += pair_weights.get(w[i : i + 2], 0)
        t_sum = 0
        for i in range(len(w) - 2):
            t_sum += triplet_weights.get(w[i : i + 3], 0)
        trans_score[w] = p_sum + t_sum

    out_lines: list[str] = []
    for _ in range(q_ops):
        op = next(it)
        if op == "SELECT":
            target = next(it)
            selected[target] = selected.get(target, 0) + 1
        elif op == "TYPE":
            prefix = next(it)
            matches = [w for w in words if w.startswith(prefix)]
            if not matches:
                out_lines.append("0")
            else:
                ranked = []
                for w in matches:
                    total = freq[w] + selected[w] * b_bonus + trans_score[w]
                    ranked.append((-total, w, total))
                ranked.sort(key=lambda item: (item[0], item[1]))
                out_lines.append(str(len(matches)))
                for _, w, total in ranked[:k_limit]:
                    out_lines.append(f"{w} {total}")

    sys.stdout.write("\n".join(out_lines))


if __name__ == "__main__":
    solve()
