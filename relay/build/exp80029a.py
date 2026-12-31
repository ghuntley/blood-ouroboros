from collections import deque
import json

D = "__INSERT_TABLE__"
K = "pada80029"


class Source(str):
    pass


labels = {
    K: [
        "Pada",
        "revcompgeek 2009 3-level binary switch-tree & 8-bit-stack esolang (., o, O, q, Q, 0, 1, ~, v, ^, #, ?, *, w, r) / C17 WASI",
    ]
}


def _next_sw(sw, op):
    s0 = (sw >> 6) & 1
    s1 = [(sw >> 5) & 1, (sw >> 4) & 1]
    s2 = [(sw >> 3) & 1, (sw >> 2) & 1, (sw >> 1) & 1, sw & 1]
    if op == ".":
        s0 ^= 1
    elif op == "o":
        s1[s0] ^= 1
    elif op == "O":
        s2[s0 * 2 + s1[s0]] ^= 1
    elif op == "q":
        s0 ^= 1
        s1[s0] ^= 1
    elif op == "Q":
        s0 ^= 1
        s1[s0] ^= 1
        s2[s0 * 2 + s1[s0]] ^= 1
    return (s0 << 6) | (s1[0] << 5) | (s1[1] << 4) | (s2[0] << 3) | (s2[1] << 2) | (s2[2] << 1) | s2[3]


def _cur_bit(sw):
    s0 = (sw >> 6) & 1
    b1 = (sw >> (5 - s0)) & 1
    b2 = (sw >> (3 - (s0 * 2 + b1))) & 1
    return s0 * 4 + b1 * 2 + b2


def _build_tables():
    dist_path = [None] * 1024
    dist_sw = [0] * 1024
    reset_sw = [""] * 128
    for start in range(128):
        q = deque([(start, "")])
        seen = {start}
        while q:
            sw, path = q.popleft()
            if sw == 0 and start != 0 and not reset_sw[start]:
                reset_sw[start] = path
            cb = _cur_bit(sw)
            idx = start * 8 + cb
            if dist_path[idx] is None:
                dist_path[idx] = path
                dist_sw[idx] = sw
            for op in ".oOqQ":
                ns = _next_sw(sw, op)
                if ns not in seen:
                    seen.add(ns)
                    q.append((ns, path + op))
    bit_list = [tuple(b for b in range(8) if (v >> (7 - b)) & 1) for v in range(256)]
    return dist_path, dist_sw, reset_sw, bit_list


_DIST_PATH, _DIST_SW, _RESET_SW, _BIT_LIST = _build_tables()


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    dp = _DIST_PATH
    dsw = _DIST_SW
    bl = _BIT_LIST
    sw = 0
    bits = 0
    out = []
    append = out.append
    for c in d.encode("ascii"):
        diff = bits ^ c
        if diff:
            for b in bl[diff]:
                idx = sw * 8 + b
                append(dp[idx] + "~")
                sw = dsw[idx]
            bits = c
        idx = sw * 8
        append(dp[idx] + "w")
        sw = dsw[idx]
    if bits:
        for b in bl[bits]:
            idx = sw * 8 + b
            append(dp[idx] + "~")
            sw = dsw[idx]
    if sw:
        append(_RESET_SW[sw])
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = dyn(left) + D + dyn(right)
    res = Source(code)
    res.raw = raw
    return res


def _slot(t):
    m = "@@PADA_SLOT@@"
    while m in t:
        m = "@" + m + "@"
    return m


def js_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    slot = _slot(t)
    body = t.replace(D, slot)
    dp_json = json.dumps(_DIST_PATH)
    dsw_json = json.dumps(_DIST_SW)
    rsw_json = json.dumps(_RESET_SW)
    bl_json = json.dumps(_BIT_LIST)
    return (
        f"const d = '{D}';\n"
        f"const dp = {dp_json};\n"
        f"const dsw = {dsw_json};\n"
        f"const rsw = {rsw_json};\n"
        f"const bl = {bl_json};\n"
        "let sw = 0, bits = 0;\n"
        "const out = [];\n"
        "for (let i = 0; i < d.length; i++) {\n"
        "  const c = d.charCodeAt(i);\n"
        "  const diff = bits ^ c;\n"
        "  if (diff) {\n"
        "    const bs = bl[diff];\n"
        "    for (let j = 0; j < bs.length; j++) {\n"
        "      const idx = sw * 8 + bs[j];\n"
        "      out.push(dp[idx], '~');\n"
        "      sw = dsw[idx];\n"
        "    }\n"
        "    bits = c;\n"
        "  }\n"
        "  const idx = sw * 8;\n"
        "  out.push(dp[idx], 'w');\n"
        "  sw = dsw[idx];\n"
        "}\n"
        "if (bits) {\n"
        "  const bs = bl[bits];\n"
        "  for (let j = 0; j < bs.length; j++) {\n"
        "    const idx = sw * 8 + bs[j];\n"
        "    out.push(dp[idx], '~');\n"
        "    sw = dsw[idx];\n"
        "  }\n"
        "}\n"
        "if (sw) out.push(rsw[sw]);\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(out.join('')));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    slot = _slot(t)
    body = t.replace(D, slot)
    dp_json = json.dumps(_DIST_PATH)
    dsw_json = json.dumps(_DIST_SW)
    rsw_json = json.dumps(_RESET_SW)
    bl_json = json.dumps(_BIT_LIST)
    return (
        f"d = '{D}'\n"
        f"dp = {dp_json}\n"
        f"dsw = {dsw_json}\n"
        f"rsw = {rsw_json}\n"
        f"bl = {bl_json}\n"
        "sw = 0\n"
        "bits = 0\n"
        "out = []\n"
        "app = out.append\n"
        "for c in d.encode('ascii'):\n"
        "    diff = bits ^ c\n"
        "    if diff:\n"
        "        for b in bl[diff]:\n"
        "            idx = sw * 8 + b\n"
        "            app(dp[idx] + '~')\n"
        "            sw = dsw[idx]\n"
        "        bits = c\n"
        "    idx = sw * 8\n"
        "    app(dp[idx] + 'w')\n"
        "    sw = dsw[idx]\n"
        "if bits:\n"
        "    for b in bl[bits]:\n"
        "        idx = sw * 8 + b\n"
        "        app(dp[idx] + '~')\n"
        "        sw = dsw[idx]\n"
        "if sw:\n"
        "    app(rsw[sw])\n"
        f"print({body!r}.replace({slot!r}, ''.join(out)), end='')\n"
    )


wrap = {K: emit}


def _make_tests():
    # 1. Spec Hello World
    t1 = (
        "O~.~.OwoO~Q~.OwoO~.O~qwwo~O~owO~o~O~oOw.~O~.w~.~O~Q~OwQ~.~O~wQ~q~OwO~.O~qwQ~.wO~oOw~O~Qw",
        "Hello, World!\n",
    )
    # 2. Bit stack (v/^) and lock (#) with explicit 1/0:
    # Set 'A' (01000001): bit 1 = 1, bit 7 = 1. Push bit 1, lock bit 1, try '0' (ignored),
    # unlock, set '0', pop bit 1 back to 1, write 'A'.
    t2 = (
        "O1v#0#0^Q1Ow" + "0" * 0,
        "A",
    )
    # Wait: let's compute exact tests dynamically below? No, static literals!
    return [t1, t2]


tests = [
    (
        "O~.~.OwoO~Q~.OwoO~.O~qwwo~O~owO~o~O~oOw.~O~.w~.~O~Q~OwQ~.~O~wQ~q~OwO~.O~qwQ~.wO~oOw~O~Qw",
        "Hello, World!\n",
    ),
    (
        "O1v#0#0^.1O1o1O1.Owq0.w",
        "OK",
    ),
    (
        "o1O1.1.Q1?wq?w.Q0O0q0.Q1q*ww.Q1O1ow",
        "93",
    ),
    (
        dyn("Pada!"),
        "Pada!",
    ),
]

bad = {
    K: [
        "",
        "O~X",
        "^",
        ".1~?*",
    ]
}


def register(reg):
    reg(K, "exp80029a", [], tests, "https://esolangs.org/wiki/Pada")
