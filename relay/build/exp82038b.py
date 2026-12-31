"""Builder module for Wave 820 Lane 38 (exp82038b): trainfuck."""
import json

D = '__INSERT_TABLE__'
K = 'trainfuck82038'
NAME = 'trainfuck'
REF = 'https://github.com/taco-c/trainfuck'
K_CELLS = 64


class Source(str):
    pass


def _mv(delta):
    if delta == 0:
        return ''
    if delta == 1:
        return '>'
    if delta == -1:
        return '<'
    return f'>{delta}' if delta > 0 else f'<{-delta}'


def _val_delta(cur, tgt):
    if cur == tgt:
        return ''
    diff = tgt - cur
    if diff == 1:
        return '+'
    if diff == -1:
        return '-'
    return f'+{diff}' if diff > 0 else f'-{-diff}'


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    cells = [0] * K_CELLS
    last_used = [0] * K_CELLS
    val_to_idx = {}
    ptr = 0
    step = 0
    out = []
    for ch in d:
        step += 1
        t = ord(ch)
        best_j = val_to_idx.get(t, -1)
        if best_j == -1:
            # Find least recently used cell (preferring unused 0-cells first)
            best_score = 10**18
            for j in range(K_CELLS):
                sc = last_used[j]
                if sc < best_score:
                    best_score = sc
                    best_j = j
            old_v = cells[best_j]
            if old_v != 0 and val_to_idx.get(old_v) == best_j:
                del val_to_idx[old_v]
            out.append(_mv(best_j - ptr))
            out.append(_val_delta(old_v, t))
            out.append('.')
            cells[best_j] = t
            val_to_idx[t] = best_j
        else:
            out.append(_mv(best_j - ptr))
            out.append('.')
        last_used[best_j] = step
        ptr = best_j
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    # Isolate left ([0..K-1]), D ([K..2K-1]), and right ([2K..3K-1]) using @>N pointer resets
    body = dyn(left) + f'@>{K_CELLS}' + D + f'@>{2 * K_CELLS}' + dyn(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@TF_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = f'~T{i}~'
    return tag


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    a, b = body.split(slot)
    a_js = "'" + _escape_js_single(a) + "'"
    b_js = "'" + _escape_js_single(b) + "'"
    res = (
        f"const d = '{D}';"
        f"const K = {K_CELLS};"
        "const cells = new Int32Array(K);"
        "const lastUsed = new Int32Array(K);"
        "const valToIdx = new Int32Array(256).fill(-1);"
        "let ptr = 0, step = 0;"
        "const out = [];"
        "for (let i = 0; i < d.length; i++) {"
        "  step++;"
        "  const tv = d.charCodeAt(i);"
        "  let bj = valToIdx[tv];"
        "  if (bj === -1) {"
        "    let bs = 1e18;"
        "    for (let j = 0; j < K; j++) {"
        "      if (lastUsed[j] < bs) { bs = lastUsed[j]; bj = j; }"
        "    }"
        "    const ov = cells[bj];"
        "    if (ov !== 0 && valToIdx[ov] === bj) valToIdx[ov] = -1;"
        "    const mv = bj - ptr;"
        "    if (mv === 1) out.push('>');"
        "    else if (mv === -1) out.push('<');"
        "    else if (mv > 1) out.push('>' + mv);"
        "    else if (mv < -1) out.push('<' + (-mv));"
        "    const df = tv - ov;"
        "    if (df === 1) out.push('+');"
        "    else if (df === -1) out.push('-');"
        "    else if (df > 1) out.push('+' + df);"
        "    else if (df < -1) out.push('-' + (-df));"
        "    out.push('.');"
        "    cells[bj] = tv;"
        "    valToIdx[tv] = bj;"
        "  } else {"
        "    const mv = bj - ptr;"
        "    if (mv === 1) out.push('>');"
        "    else if (mv === -1) out.push('<');"
        "    else if (mv > 1) out.push('>' + mv);"
        "    else if (mv < -1) out.push('<' + (-mv));"
        "    out.push('.');"
        "  }"
        "  lastUsed[bj] = step;"
        "  ptr = bj;"
        "}"
        f"std.out.puts({a_js} + out.join('') + {b_js});\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    a, b = body.split(slot)
    lines = [
        f"d = {D!r}",
        f"K = {K_CELLS}",
        "cells = [0] * K",
        "last_used = [0] * K",
        "val_to_idx = {}",
        "ptr = 0",
        "step = 0",
        "out = []",
        "for ch in d:",
        "    step += 1",
        "    t = ord(ch)",
        "    bj = val_to_idx.get(t, -1)",
        "    if bj == -1:",
        "        bs = 10**18",
        "        for j in range(K):",
        "            if last_used[j] < bs:",
        "                bs = last_used[j]",
        "                bj = j",
        "        ov = cells[bj]",
        "        if ov != 0 and val_to_idx.get(ov) == bj:",
        "            del val_to_idx[ov]",
        "        mv = bj - ptr",
        "        if mv == 1: out.append('>')",
        "        elif mv == -1: out.append('<')",
        "        elif mv > 1: out.append('>' + str(mv))",
        "        elif mv < -1: out.append('<' + str(-mv))",
        "        df = t - ov",
        "        if df == 1: out.append('+')",
        "        elif df == -1: out.append('-')",
        "        elif df > 1: out.append('+' + str(df))",
        "        elif df < -1: out.append('-' + str(-df))",
        "        out.append('.')",
        "        cells[bj] = t",
        "        val_to_idx[t] = bj",
        "    else:",
        "        mv = bj - ptr",
        "        if mv == 1: out.append('>')",
        "        elif mv == -1: out.append('<')",
        "        elif mv > 1: out.append('>' + str(mv))",
        "        elif mv < -1: out.append('<' + str(-mv))",
        "        out.append('.')",
        "    last_used[bj] = step",
        "    ptr = bj",
        f"print({a!r} + ''.join(out) + {b!r}, end='')",
    ]
    return '\n'.join(lines) + '\n'


labels = {
    K: [
        NAME,
        'Brainfuck-derived esolang with run-length numeric ops (+N/-N/>N/<N/.N/:N), decimal output (:), and pointer reset (@) / QuickJS',
    ]
}

wrap = {K: emit}

bad = {
    K: [
        '+65,.',    # ',' input instruction does not exist
        '+256.',    # number > 255 max cell value
        '<',        # tape pointer underflow
        '+[+',      # unclosed '['
        '65.',      # standalone digit outside instruction
    ]
}


def register(reg):
    tests = [
        ('+72.+29.+7..+3.-67.-12.+55.+24.+3.-6.-8.-67.-23.', 'Hello, World!\n'),
        ('+20[->+11<]>:>+44.>+150[-25>+<]>:', '220,6'),
        ('+65@>200+66@.@>200.', 'AB'),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp82038b_trainfuck.js'], tests, REF)
