import json

D = "__INSERT_TABLE__"
K = "bfmachine80038"
NAME = "BF machine"
REF = "https://esolangs.org/wiki/BF_machine"
K_CELLS = 12


class Source(str):
    pass


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    cells = [0] * K_CELLS
    ptr = 0
    out = []
    for ch in d:
        t = ord(ch)
        best_cost = 10**9
        best_j = 0
        best_mode = 0
        for j in range(K_CELLS):
            mv = abs(j - ptr)
            cur = cells[j]
            df = abs(t - cur)
            clear_cost = 3 + t
            if clear_cost < df:
                cost = mv + clear_cost + 1
                mode = 2
            else:
                cost = mv + df + 1
                mode = 1 if t >= cur else 0
            if cost < best_cost:
                best_cost = cost
                best_j = j
                best_mode = mode
        if best_j > ptr:
            out.append(">" * (best_j - ptr))
        elif best_j < ptr:
            out.append("<" * (ptr - best_j))
        cur = cells[best_j]
        if best_mode == 2:
            out.append("[-]" + ("+" * t))
        elif best_mode == 1:
            out.append("+" * (t - cur))
        else:
            out.append("-" * (cur - t))
        out.append(".")
        cells[best_j] = t
        ptr = best_j
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    # Isolate left, D, and right onto disjoint K_CELLS tape windows:
    # left uses [0..K-1], then '>'*K moves to >= K (zeroed);
    # D uses [base_D .. base_D+K-1], then '>'*K moves to >= base_D+K (zeroed).
    body = dyn(left) + (">" * K_CELLS) + D + (">" * K_CELLS) + dyn(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = "@@BFM_SLOT@@"
    while m in t:
        m = "@" + m + "@"
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    lines = [
        f"const d = {json.dumps(D)};",
        f"const K = {K_CELLS};",
        "const cells = new Int32Array(K);",
        "let ptr = 0;",
        "const chunks = [];",
        "for (let i = 0; i < d.length; i++) {",
        "  const t = d.charCodeAt(i);",
        "  let bestCost = 1e9, bestJ = 0, bestMode = 0;",
        "  for (let j = 0; j < K; j++) {",
        "    const mv = j >= ptr ? (j - ptr) : (ptr - j);",
        "    const cur = cells[j];",
        "    const df = t >= cur ? (t - cur) : (cur - t);",
        "    const clr = 3 + t;",
        "    let cost, mode;",
        "    if (clr < df) { cost = mv + clr + 1; mode = 2; }",
        "    else { cost = mv + df + 1; mode = t >= cur ? 1 : 0; }",
        "    if (cost < bestCost) { bestCost = cost; bestJ = j; bestMode = mode; }",
        "  }",
        "  if (bestJ > ptr) chunks.push('>'.repeat(bestJ - ptr));",
        "  else if (bestJ < ptr) chunks.push('<'.repeat(ptr - bestJ));",
        "  const cur = cells[bestJ];",
        "  if (bestMode === 2) chunks.push('[-]' + '+'.repeat(t));",
        "  else if (bestMode === 1) chunks.push('+'.repeat(t - cur));",
        "  else chunks.push('-'.repeat(cur - t));",
        "  chunks.push('.');",
        "  cells[bestJ] = t;",
        "  ptr = bestJ;",
        "}",
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(chunks.join('')));",
    ]
    return "\n".join(lines) + "\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    lines = [
        f"d = {json.dumps(D)}",
        f"K = {K_CELLS}",
        "cells = [0] * K",
        "ptr = 0",
        "out = []",
        "for ch in d:",
        "    t = ord(ch)",
        "    best_cost = 10**9",
        "    best_j = 0",
        "    best_mode = 0",
        "    for j in range(K):",
        "        mv = abs(j - ptr)",
        "        cur = cells[j]",
        "        df = abs(t - cur)",
        "        clr = 3 + t",
        "        if clr < df:",
        "            cost = mv + clr + 1",
        "            mode = 2",
        "        else:",
        "            cost = mv + df + 1",
        "            mode = 1 if t >= cur else 0",
        "        if cost < best_cost:",
        "            best_cost = cost",
        "            best_j = j",
        "            best_mode = mode",
        "    if best_j > ptr:",
        "        out.append('>' * (best_j - ptr))",
        "    elif best_j < ptr:",
        "        out.append('<' * (ptr - best_j))",
        "    cur = cells[best_j]",
        "    if best_mode == 2:",
        "        out.append('[-]' + '+' * t)",
        "    elif best_mode == 1:",
        "        out.append('+' * (t - cur))",
        "    else:",
        "        out.append('-' * (cur - t))",
        "    out.append('.')",
        "    cells[best_j] = t",
        "    ptr = best_j",
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, ''.join(out)), end='')",
    ]
    return "\n".join(lines) + "\n"


labels = {
    K: [
        NAME,
        "Hardware Brainfuck derivative (320x240 1-bit pixel @/?, $ keydown, non-wrapping 0..76799 cells) / QuickJS",
    ]
}

wrap = {K: emit}

bad = {
    K: [
        "-",       # underflow below 0 (must error instead of wrapping)
        "+[+]",    # overflow past 76799 (must error instead of wrapping)
        "<",       # tape pointer underflow
        "[+",      # unclosed '['
        "]",       # unmatched ']'
    ]
}


def register(reg):
    # 1. Pixel screen (@ flip, ? read) on pixel 65 -> "P10"
    t1 = (
        "++++++++[>++++++++++<-]>."
        ">++++++[>++++++++++<-]>+++++@"
        ">++++++[>++++++++++<-]>+++++?"
        "++++++++++++++++++++++++++++++++++++++++++++++++."
        "[-]"
        "<<@"
        ">>++++++[>++++++++++<-]>+++++?"
        "++++++++++++++++++++++++++++++++++++++++++++++++."
    )
    # 2. Non-wrapping >255 cell value (300) + pixel 300 (@ / ?) -> "300:1"
    t2 = (
        "+++[>++++++++++[>++++++++++<-]<-]>>@"
        ">+++[>++++++++++[>++++++++++<-]<-]>>?"
        ">++++++[>++++++++<-]>"
        "+++.---..++++++++++."
        "----------"
        "<<[>>+<<-]>>."
    )
    # 3. Loop countdown -> "54321"
    t3 = "+++++[>++++++++++<-]>+++<+++++[>.-<-]"
    tests = [
        (t1, "P10"),
        (t2, "300:1"),
        (t3, "54321"),
    ]
    reg(K, "qjs", ["--std", "--script", "/tools/exp80038b_bfmachine.js"], tests, REF)
