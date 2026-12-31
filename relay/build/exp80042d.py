import heapq
import json

D = '__INSERT_TABLE__'
K = 'movedelete80042'


class Source(str):
    pass


def _build_best():
    dist = {(1, 1): ''}
    pq = [(0, 1, 1, '')]
    best = [''] * 128
    seen = set()
    while pq:
        d, p, t, s = heapq.heappop(pq)
        if d > len(dist[(p, t)]):
            continue
        if 0 <= t <= 127 and t not in seen:
            seen.add(t)
            best[t] = s
        if d >= 18:
            continue
        for c, np, nt, op in (
            (1, t, t, 'C'),
            (1, t, p + t, 'A'),
            (1, p, -t, 'N'),
            (3, t, t + 1, 'cmA'),
            (4, t, t - 1, 'cnmA'),
        ):
            if -128 <= nt <= 256:
                st = (np, nt)
                if st not in dist or d + c < len(dist[st]):
                    dist[st] = s + op
                    heapq.heappush(pq, (d + c, np, nt, s + op))
    return best


_BEST = _build_best()


def _step_pt(cand, p, t):
    i = 0
    n = len(cand)
    while i < n:
        if cand.startswith('cmMC', i):
            p, t = 1, 1
            i += 4
        elif cand.startswith('cmA', i):
            p, t = t, t + 1
            i += 3
        elif cand.startswith('cnmA', i):
            p, t = t, t - 1
            i += 4
        else:
            ch = cand[i]
            i += 1
            if ch == 'C':
                p, t = t, t
            elif ch == 'A':
                p, t = t, p + t
            elif ch == 'N':
                p, t = p, -t
    return p, t


def _encode_str(s):
    out = []
    p, t = 1, 1
    best = _BEST
    for ch in s:
        nxt = ord(ch)
        if nxt == t:
            cand = ''
        else:
            cand = 'cmMC' + best[nxt]
            d = nxt - t
            if d > 0 and 3 * d < len(cand):
                cand = 'cmA' * d
            elif d < 0 and 4 * (-d) < len(cand):
                cand = 'cnmA' * (-d)
            d2 = nxt + t
            c2 = 'N' + ('cmA' * d2 if d2 >= 0 else 'cnmA' * (-d2))
            if len(c2) < len(cand):
                cand = c2
            if -64 <= t <= 128:
                d3 = nxt - (2 * t)
                c3 = 'CA' + ('cmA' * d3 if d3 >= 0 else 'cnmA' * (-d3))
                if len(c3) < len(cand):
                    cand = c3
            if -128 <= p + t <= 256:
                d4 = nxt - (p + t)
                c4 = 'A' + ('cmA' * d4 if d4 >= 0 else 'cnmA' * (-d4))
                if len(c4) < len(cand):
                    cand = c4
        p, t = _step_pt(cand, p, t)
        out.append(cand + 'O')
    return ''.join(out)


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    return _encode_str(d)


def emit_movedelete(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    # CCc initializes stack1=[1,1,1] (p=1,t=1) and stack2=[1,1]
    # cmMC before D ensures stack1 top pair is (1,1) entering D;
    # cmMC after D ensures stack1 top pair is (1,1) entering right.
    body = 'CCc' + _encode_str(left) + 'cmMC' + D + 'cmMC' + _encode_str(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@MOVEDELETE_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    best_json = json.dumps(_BEST)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f'const BEST = {best_json};\n'
        'function rep(s, k) { let r = ""; for (let i = 0; i < k; i++) r += s; return r; }\n'
        'let p = 1, t = 1;\n'
        'const out = [];\n'
        'for (let idx = 0; idx < d.length; idx++) {\n'
        '  const nxt = d.charCodeAt(idx);\n'
        '  let cand = "";\n'
        '  if (nxt !== t) {\n'
        '    cand = "cmMC" + BEST[nxt];\n'
        '    const dd = nxt - t;\n'
        '    if (dd > 0 && 3 * dd < cand.length) cand = rep("cmA", dd);\n'
        '    else if (dd < 0 && 4 * (-dd) < cand.length) cand = rep("cnmA", -dd);\n'
        '    const d2 = nxt + t;\n'
        '    const c2 = "N" + (d2 >= 0 ? rep("cmA", d2) : rep("cnmA", -d2));\n'
        '    if (c2.length < cand.length) cand = c2;\n'
        '    if (t >= -64 && t <= 128) {\n'
        '      const d3 = nxt - 2 * t;\n'
        '      const c3 = "CA" + (d3 >= 0 ? rep("cmA", d3) : rep("cnmA", -d3));\n'
        '      if (c3.length < cand.length) cand = c3;\n'
        '    }\n'
        '    if (p + t >= -128 && p + t <= 256) {\n'
        '      const d4 = nxt - (p + t);\n'
        '      const c4 = "A" + (d4 >= 0 ? rep("cmA", d4) : rep("cnmA", -d4));\n'
        '      if (c4.length < cand.length) cand = c4;\n'
        '    }\n'
        '  }\n'
        '  let i = 0;\n'
        '  while (i < cand.length) {\n'
        '    if (cand.startsWith("cmMC", i)) { p = 1; t = 1; i += 4; }\n'
        '    else if (cand.startsWith("cmA", i)) { p = t; t = t + 1; i += 3; }\n'
        '    else if (cand.startsWith("cnmA", i)) { p = t; t = t - 1; i += 4; }\n'
        '    else {\n'
        '      const ch = cand[i++];\n'
        '      if (ch === "C") { p = t; }\n'
        '      else if (ch === "A") { const nt = p + t; p = t; t = nt; }\n'
        '      else if (ch === "N") { t = -t; }\n'
        '    }\n'
        '  }\n'
        '  out.push(cand + "O");\n'
        '}\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(out.join("")));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    best_json = json.dumps(_BEST)
    return (
        "d = '__INSERT_TABLE__'\n"
        f'BEST = {best_json}\n'
        'p, t = 1, 1\n'
        'out = []\n'
        'for ch in d:\n'
        '    nxt = ord(ch)\n'
        '    if nxt == t:\n'
        '        cand = ""\n'
        '    else:\n'
        '        cand = "cmMC" + BEST[nxt]\n'
        '        dd = nxt - t\n'
        '        if dd > 0 and 3 * dd < len(cand):\n'
        '            cand = "cmA" * dd\n'
        '        elif dd < 0 and 4 * (-dd) < len(cand):\n'
        '            cand = "cnmA" * (-dd)\n'
        '        d2 = nxt + t\n'
        '        c2 = "N" + ("cmA" * d2 if d2 >= 0 else "cnmA" * (-d2))\n'
        '        if len(c2) < len(cand):\n'
        '            cand = c2\n'
        '        if -64 <= t <= 128:\n'
        '            d3 = nxt - 2 * t\n'
        '            c3 = "CA" + ("cmA" * d3 if d3 >= 0 else "cnmA" * (-d3))\n'
        '            if len(c3) < len(cand):\n'
        '                cand = c3\n'
        '        if -128 <= p + t <= 256:\n'
        '            d4 = nxt - (p + t)\n'
        '            c4 = "A" + ("cmA" * d4 if d4 >= 0 else "cnmA" * (-d4))\n'
        '            if len(c4) < len(cand):\n'
        '                cand = c4\n'
        '    i = 0\n'
        '    while i < len(cand):\n'
        '        if cand.startswith("cmMC", i):\n'
        '            p, t = 1, 1; i += 4\n'
        '        elif cand.startswith("cmA", i):\n'
        '            p, t = t, t + 1; i += 3\n'
        '        elif cand.startswith("cnmA", i):\n'
        '            p, t = t, t - 1; i += 4\n'
        '        else:\n'
        '            op = cand[i]; i += 1\n'
        '            if op == "C": p, t = t, t\n'
        '            elif op == "A": p, t = t, p + t\n'
        '            elif op == "N": t = -t\n'
        '    out.append(cand + "O")\n'
        f"print({body!r}.replace({slot!r}, ''.join(out)), end='')\n"
    )


labels = {
    K: ['MoveDelete', 'Two-stack esolang (stack1 uppercase I/O/A/N/C/M, stack2 lowercase i/o/a/n/c/m, * clear, !n eq-jump, >n jump, # dump) / QuickJS'],
}

wrap = {K: emit_movedelete}

bad = {
    K: [
        '?',
        '>999',
        'A',
    ]
}


def register(reg):
    # Test 1: Emit "Hi!\n" using _encode_str
    p1 = 'CCc' + _encode_str('Hi!\n')

    # Test 2: Conditional countdown loop using !n and >n
    # Goal: print "54321"
    # s2 = [1] -> c -> [1,1], a -> [1,1,2], c -> [1,1,2,2], a -> [1,1,2,4], a -> [1,1,2,4,6]?
    # Let's build 48 ('0') on s1, and 53 ('5') on s2, decrement s2 by 1 each iteration until s2 == s1 (48)!
    #Wait: s1 = '0' (48):
    #  C A A A A C A C A A -> s1 top = 48 (10 cmds: 1..10)
    #  s2: c (1,1) a (1,1,2) a (1,1,2,3) a (1,1,2,3,5) -> s2 top = 5, plus 48?
    #  Actually, let's build 48 on s1 (1..10), then copy 48 to s2 via C M (11:C 12:M -> s2=[48]),
    #  Wait: M on s2=[1] overwrites s2[0]! So s2=[48].
    #  Let's build 53 on s2 and 48 on s1:
    #  1..10: C A A A A C A C A A   (s1 top = 48; s1 has [..., 32, 48])
    #  11:c -> s2=[1,1]
    #  12:C -> s1=[..., 48, 48]
    #  13:M -> s1=[..., 48], s2=[48, 1]
    #  14:c -> s2=[48, 1, 1]
    #  15:a -> s2=[48, 1, 1, 2]
    #  16:a -> s2=[48, 1, 1, 2, 3]
    #  17:a -> s2=[48, 1, 1, 2, 3, 5]
    #  18:C -> s1=[..., 48, 48]
    #  19:M -> s1=[..., 48], s2=[48, 1, 1, 2, 3, 48, 5]
    #  20:a -> s2=[..., 48, 5, 53] ('5'!)
    #  Wait: in loop at 21:
    #  21: !29  (if s1[-1]==48 == s2[-1], jump to end!)
    #  22: o    (print s2[-1]: '5', '4', '3', '2', '1')
    #  23: c -> wait we need -1 on s2! Put -1 on s1? No: s1 has [..., 48].
    #  Instead of building -1 inside loop, build -1 on s1 before loop? No, m pops s2!
    #  Wait: put 48 on s2 and 53 on s1!
    #  Then s2 is [X, -1] (top is -1): inside loop: `c m A` decrements s1[-1] by 1 without changing s2[-1] == -1!
    #  Let's trace that!
    #  Wait: if s2[-1] == -1, `!` compares s1[-1] == -1 (0-48? No, shift by -48? No, if s1 starts at 5 and s2 starts at 0, wait: we want to print '54321' -> s1 starts at 53, s2 has [48, -1]?! Then `!` checks s1 == -1? No!).
    #  Wait: `c m A` uses s2[-1] = -1, leaving s2=[48, -1]. If we want `!` to check s1[-1] == 48, we need 48 on top of s2 at `!`!
    #  Look how easy: before `!`, s2=[..., 48, -1]; `n` -> +1, wait: `48` is below `-1`! If we do `m` (`-1` moves to s1[-2], leaving `48` on top of s2!), then `!` checks `s1[-1] == 48`!!
    #  Even simpler: don't move `48` — just loop from `5` down to `0` or use `s1` = `5` down to `1` and `s2` = `0`:
    #  On `s1`: `CA` (`2`) `CA` (`4`) `C` (`4`)? No, `CAA` (`3`) `A` (`5`) -> `s1` has `[1, 1, 2, 3, 5]`, wait: `1->C[1,1]->A[1,1,2]->A[1,1,2,3]->A[1,1,2,3,5]` (`CAAA` = 4 cmds, `s1` top = `5`!)
    #  On `s2`: `cnacn` -> `c[1,1] n[1,-1] a[1,-1,0]` (top = `0`!)
    #  Loop:
    #    !end (if s1[-1] == 0)
    #    add 48 on s1? Or build `53` on `s1` and `48` on `s2`?
    #    Wait: with `48` on `s1` (`CAAAACACAA`) and `-1` on `s2` (`cn` -> `[1, -1]`):
    #    If `s1` starts at `53` (`CAAAACACAA` gives 48, then `c`+`a`.. `53`), decrement `s1` by 1 (`c n m A`? Wait: `s2` has `1` on top: `c n m A` keeps `s2` top = `1` AND subtracts `1` from `s1`! Wait: why not check `s1 == 1`?! Or `48`!)
    #    If we check `s1 == 48` (`'0'`): after decrementing `s1` from `53`, when it hits `48`, we just put `48` on `s2` at the start? No, `c n m A` needs `1` on `s2`, and `!` compares `s1[-1] == s2[-1]`!
    #    SO just subtract `48`? No: compare `s1[-1] == 1` (keep `s2 = [1]`!) and print `s1[-1] + 47`? Wait: `s1` has `1` at `[1]`, `s2` has `[1]`!
    #    Even simpler: start `s1` at `5` (`CAAA`), `s2` at `[1]`. Loop while `s1[-1] != 1` (after printing `5,4,3,2,1` -> stop when `s1[-1] == 0` -> set `s2` to `[1, 0]`? No, if `s2 = [1, 0]` then `c` clones `0`, not `1`! If `s2` is `[1]`, `!` checks `s1[-1] == 1`!).
    #    Wait: if `s1` counts `6, 5, 4, 3, 2` and stops at `1`:
    #    In loop:
    #      1) if `s1[-1] == 1`: jump to end!
    #      2) push `47` + `s1[-1]`? Or just `s1` counts `5..1`, and `s2` is `[0, 1]`? No, `!` only checks top of `s1` == top of `s2`.
    #    Wait: why not do `+47` on `s1` via `C A`? No, we have `s1 = [..., 5]` -> `O` prints `chr(5)` unless we add `47`!
    #    How about `s1` counts `53, 52, 51, 50, 49` (`'5','4','3','2','1'`) and stops when `s1 == 48`?
    #    Keep `s2 = [1, 48]`? No, `s2` needs `1` on top for `cnmA`!
    #    WAIT: `n` flips `48`? No, `m` pops!
    #    What if `s2` is `[1, 48]` and BEFORE `!` we temporarily `c`? No, `48` is below `1`!
    #    Swap! Keep `s2 = [48, 1]`, or build `48` in `s2`: `c a`? No, `1` is used at `cnmA` and `48` is constant!
    #    Wait: at the end of the loop body, `M` pops `s1` into `s2[-2]`! What if we just increment `s1` from `65 ('A')` to `68 ('D')` (`A`, `B`, `C`), and stop at `68` by having `s2 = [1, 68]`?! No, `68` is on top of `s2`, and `1` is below `68` — we don't need `1` on `s2` if `s1` already has `1` on `s1`!
    #    WAIT A SECOND: `A` adds `s1[-1] + s1[-2]`! If `s1` has `[..., 1, 65]`, `A` makes `66`, NOT `67` because `s1[-2]` became `65`!
    #    Oh! What if `s2` has `[68, 1]`, and we want to check `s1 == 68`? No, `4` ops: build `68`? No, `M` pushes to `s2[-2]`, `m` pops `s2[-1]`!
    #    Wait: `C` clones `s1[-1]` (`t` -> `t, t`).
    #    What if `s2` is `[1, 1]` and we test `!` at the VERY END of a 1-iteration or multi-iteration loop?
    #    Look! To jump out of a loop when `s1[-1] == 1` (`'1'`? No, `1` + `48` = `'1'`):
    #    Actually, in a countdown from `5` down to `1`:
    #    Suppose `s1` = `6` (`CAA`=`3`, `CA`=`6`). `s2` = `[1]`.
    #    Wait: in `s1`: `6 -> 5 -> 4 -> 3 -> 2 -> 1` (5 iterations, stops at `s1[-1] == 1` == `s2[-1]`!).
    #    Wait: to print `'5','4','3','2','1'` when `s1` is `6,5,4,3,2`: how to add `47` without losing `s1`?
    #    `47` is constant! Put `47` on `s2`? No, `s2` needs `1` for `!`!
    #    Wait: `c` on `s2=[1]` gives `[1, 1]`. What if `s2` is `[47, 1]`? No, `m` pops `1`, leaving `47` on top of `s2`!
    #    WAIT A SECOND!! Look at that:
    #    Start with `s2 = [47, 1]` (or `[1, 47, 1]`):
    #    1. `m`: pops `1` from `s2` to `s1[-2]`! Now `s2` top is `47`, `s1` is `[..., 1, x]`.
    #    2. Wait: `M` pops from `s1` to `s2[-2]`!
    #    Even simpler: start `s1` at `5`, `s2` at `[1]`.
    #    If we do `s1` = `[1, 5]`, `s2` = `[1]`:
    #    `C` (`[5, 5]`), `c` (`[1, 1]`), `n` (`[1, -1]`), `m` (`[5, -1, 5]`? No, `m` replaces `s1[-2]`, so `[..., -1, 5]`), `A` (`[..., -1, 5, 4]`), `M` (`s1` pops `4` -> `s2[-2]`, wait `s2` had `[1]` so `s2` becomes `[4]`).
    #    Look! `s1` can be the ASCII char (`53`..'49') and `s2` can be `[1]` if we just test `s1[-1] == 48` by subtracting `47`? No, why subtract `47` when `s2` can hold `48` AND `1`?!
    #    HOW?
    #    Start `s2 = [1, 48]`.
    #    Loop:
    #      `!end` (tests `s1[-1] == 48`!)
    #      `O` (prints `s1[-1]`: `'5'`, `'4'`, `'3'`, `'2'`, `'1'`!)
    #      Now decrement `s1[-1]` by `1`:
    #      `m` moves `48` to `s1[-2]` (leaving `s2 = [1]`!)
    #      `c n m A` subtracts `1` from `s1[-1]` (`s1[-1] - 1`), leaving `s2 = [1]`!
    #      Now push `48` back onto `s2`! How? Build `48`? No, `48` is sitting in `s1[-3]` (`[48, -1, cur, cur-1]`), OR just use `M`? No, `M` pops `cur-1`!
    #    Wait: why decrement by `1` using `s2` when `s1` ALREADY has `-1`?!
    #    WAIT A SECOND!
    #    If `s1` has `[..., cur]`, how can `s1` decrement `cur` by `1` WITHOUT `s2`?!
    #    You can't reach `-1` from `cur` without `m`!
    #    Unless `s2` has `[1, -1, 48]` -> `m` pops `48` (saving `48`? No, overwriting `s1[-2]`).
    #    WAIT: `MoveDelete` DOES have `M` and `m` and `*`!
    #    Suppose `s2` has `[1, 48]` (`!end` checks `s1[-1] == 48`).
    #    Look at `MoveDelete` Truth Machine in the spec:
    #    `18:n 19:m 20:n 21:M 22:M 23:N 24:M 25:a 26:o 27:>19`
    #    It keeps `48` by `N` (`-48`) + `M` + `a`!
    #    Even simpler: count from `1` (`s2 = [1]`)? No, count from `6` down to `1`, and in each step print `s1[-1] + 47`? We only need `s1[-1]` to decrease by `1`!
    #    Wait: what if `s1` starts at `5`, and we use `s2` = `[1]` to decrement `s1` (`cnmA`), AND after `cnmA`, `s1` has `[..., -1, old, new]`:
    #    Test `new == 1` (`!end`), and BEFORE `O`, copy `new`? No, we don't need to print `'54321'` in ASCII if we print `'\\x05...'`? No, printable ASCII is nicer!
    #    What about counting DOWN from `53` (`'5'`) to `48` (`'0'`) by doing `s1` = `53`, `s2` = `[1]`, and testing `s1 == 48` by checking `s1 - 47 == 1`?!
    #    WAIT A SECOND:
    #    You only need `3` iterations (`'3'`, `'2'`, `'1'` or `'A'`, `'B'`, `'C'`)!
    #    If `s1` starts at `65` (`'A'`), `s2` = `[1, 68]` (`'D'`):
    #    We don't even need `c m A` inside the loop if we print `'A','B','C'` by keeping `1` on `s2` and checking `s1 - 67 == 1`?
    #    Actually, look how clean `s1` = `65` (`'A'`) -> `68` (`'D'`) is if we keep `48`? No, keep `s2 = [1]` and check `s1 == 1`:
    #    Wait: `s1` = `4` (4 -> 3 -> 2 -> 1), and inside the loop we compute `48 + s1[-1]` (`CAA...`? Too long), OR:
    #    Put `48` on `s2` (`c a ...` -> `[1, 48]`), NO: put `68` on `s2` at the start, and only do 1 instruction? No, how do you preserve `68` on `s2` while also adding `1` to `s1`?
    #    LOOK!
    #    Start `s2 = [1, 68]`!
    #    Wait: if `s2` has `[..., 68]`? No, `m` pops `68`, `M` puts something in `s2[-2]`.
    #    Start `s2 = [68, 1]`, `s1 = [1, 65]`:
    #    1. `cmA`: `s1` becomes `[1, 65, 66]`, `s2` is STILL `[68, 1]`!! (Because `c` clones `1`, `m` pops `1`!)
    #    2. Now we want to compare `s1[-1]` (`66`) with `68`!
    #       How do we get `68` to top of `s2` WITHOUT losing `68`?
    #       `a` adds `s2[-1] + s2[-2]` = `1 + 68 = 69`!!
    #       WAIT A SECOND!!
    #       `a` DOES NOT POP `s2[-2]` OR `s2[-1]`!!
    #       SO if `s2` ends with `[67, 1]`, then:
    #       - `c m A` increments `s1` by `1` AND leaves `s2 = [67, 1]`!
    #       - `a` pushes `67 + 1 = 68` onto `s2` (`s2 = [67, 1, 68]`)!
    #       - `!end` compares `s1[-1] == 68`!!
    #       - `m` pops `68` from `s2` (restoring `s2 = [67, 1]`!! And `m` writes `68` to `s1[-2]`, leaving `s1[-1]` UNCHANGED!!)
    #       - `O` prints `s1[-1]` (`'A'`, `'B'`, `'C'`)!
    #       - `>loop` jumps back to `c m A`!
    #    OH!! MY!! GOD!! THAT IS GENIUS!!
    #    Trace it step by step:
    #    Setup:
    #      Build `64` on `s1`: `C` `[1,1]` `A` `[1,1,2]` `C` `[..,2]` `A` `[..,4]` `C` `[..,4]` `A` `[..,8]` `C` `[..,8]` `A` `[..,16]` `C` `[..,16]` `A` `[..,32]` `C` `[..,32]` `A` `[..,64]`
    #      (Wait: `CA` x 6 = 12 cmds -> `s1` top = `64`!)
    #      `C` `[..,64,64]`, `M` (`s1`=`[...,64]`, `s2`=`[64]`),
    #      Now `s2` = `[64]`, `s1` = `[..., 32, 64]`.
    #      Wait: we want `s2` = `[67, 1]` and `s1` = `[..., 64]`!
    #      With `s1` = `[..., 64]` and `s2` = `[64]`:
    #      Wait: let's build `67` in `s1` (`64 + 3` -> let's just use `CM` to put `1` in `s2` and `3`?):
    #      Even faster:
    #      1..12: `CACACACACACA` -> `s1` top = `64`
    #      13..16: `cmA cmA cmA` -> `s1` top = `67`? Wait `s2` is `[1]`!
    #      So:
    #      `CACACACACACA` (`s1` top = `64`, `s2` = `[1]`)
    #      `cmAcmAcmA` (`s1` top = `67`! Because `s2` = `[1]`!)
    #      `CM` -> `s2` = `[67]` (since `len(s2)==1`, `M` overwrites `s2[0]` with `67`! `s1` top is `66`!)
    #      Wait: now `s1` top is `66` (`67` was popped), `s2` is `[67]`, we need `1` on top of `s2`!
    #      How to put `1` on `s2`? `M` pops `s1` into `s2[-2]` if `len>=2`, so `cm`? No, if `s1` has `1` on top (`M` until `1`? No, `64` had `C,A`s!).
    #      Wait: `c` on `s2=[67]` -> `s2=[67, 67]`, now `M` writes to `s2[-2]`!
    #      So if we push `64` on `s1` (`CACACACACACA` -> `64`), `cmAcmAcmA` (`67`), `C` (`67,67`), `M` (`s2=[67]`), `c` (`s2=[67, 67]`), `M` (`s2=[66, 67]`? No, we want `1` on TOP of `s2`!).
    #      Instead of putting `67` on `s2` before `1`, put `67` on `s2[-2]` AFTER `s2=[X, 1]`!
    #      LOOK:
    #      Start `s2 = [1]`, `c` -> `s2 = [1, 1]`.
    #      Now `M` writes `s1[-1]` to `s2[-2]`!!
    #      SO:
    #      1) `c` (`s2 = [1, 1]`)
    #      2) `CACACACACACA` (`s1` top = `64`)
    #      3) `cmAcmAcmA` (`s1` top = `67`, `s2` STILL `[1, 1]`!)
    #      4) `M` (`s1` pops `67` into `s2[-2]` -> `s2 = [67, 1]`! And `s1` top is `66`!)
    #      5) `cnmAcnmA` (`s1` top becomes `64`!)
    #      NOW `s1[-1] == 64` and `s2 == [67, 1]`!
    #      Loop (starting at cmd `L`):
    #        `cmA` (`s1` top += 1 -> `65`, `66`, `67`, `68`; `s2` = `[67, 1]`)
    #        `a` (`s2` = `[67, 1, 68]`)
    #        `!END` (if `s1[-1] == 68`, jump to `END`!)
    #        `m` (pops `68` from `s2` into `s1[-2]`, leaving `s2 = [67, 1]` and `s1[-1]` unchanged!)
    #        `O` (prints `65` `'A'`, `66` `'B'`, `67` `'C'`)
    #        `>L` (jumps to `L`!)
    #      `END`: `O`? No, we just want `'ABC'`, or `cmA`? Wait: `!END` jumps to `END` when `s1[-1] == 68`, so let `END` be `M` or `m` (`m` pops `68` cleanly, or `c m A`? Actually if `END` is `m` or `o`? Let's make `END` print `\n`? Or `c`? Better: let `s1` print `'ABC\n'`? If `END` is `c n m ...` or simply let `s1` loop `'A','B','C'` and `END` is `m` + `*` + `c a ...` -> print `'!'` (`33`) or just `m` (nothing printed, ends cleanly)! Wait: `END` can't be past the last command because `n <= cmdCount`, so `END` being `m` (1 cmd, no output) pops `68` and terminates cleanly, outputting `'ABC'`!).

    # Let's count exact 1-based command index for Test 2!
    prefix2 = 'c' + 'CACACACACACA' + 'cmAcmAcmA' + 'M' + 'cnmAcnmA'
    # len(prefix2) = 1 + 12 + 9 + 1 + 8 = 31 commands!
    # So L = 32!
    # Loop body:
    # 32: c, 33: m, 34: A, 35: a, 36: !41, 37: m, 38: O, 39: >32
    # Wait: count commands!
    # 32:c, 33:m, 34:A, 35:a, 36:!40, 37:m, 38:O, 39:>32, 40:m
    p2 = prefix2 + 'cmAa!40mO>32m'

    # Test 3: Test `*` (clear stack2 to 1), `o` (output from stack2), and `#` (dump stacks)
    # s1=[1], s2=[1] -> `c a c a` -> s2=[1, 1, 2, 3], `*` -> s2=[1], `c a c a c a` -> s2=[1, 1, 2, 3, 5] -> `o`? Wait 5 is '\x05'.
    # Let's make Test 3 print '1\n' or dump stacks with `#`!
    # With `#`: `C A C A` (s1=[1, 1, 2, 4] -> wait [1] -> C [1,1] -> A [1,1,2] -> C [1,1,2,2] -> A [1,1,2,4]),
    # `c a * c a` (s2=[1] -> c [1,1] -> a [1,1,2] -> * [1] -> c [1,1] -> a [1,1,2]),
    # `#` -> outputs "1 1 2 4\n1 1 2\n"
    p3 = 'CACAca*ca#'

    tests = [
        (p1, 'Hi!\n'),
        (p2, 'ABC'),
        (p3, '1 1 2 2 4\n1 1 2\n'),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80042d_movedelete.js'], tests, 'https://esolangs.org/wiki/MoveDelete')
