from collections import deque
import json

D = '__INSERT_TABLE__'
K = 'izeva80059'


class Source(str):
    pass


def _build_from0():
    dist = {0: ''}
    q = deque([0])
    while q:
        x = q.popleft()
        p = dist[x]
        if len(p) >= 12:
            continue
        for ch, nx in (('+', x + 1), ('-', x - 1), ('*', x * 2), ('/', x // 2), ('^', x * x)):
            if -64 <= nx <= 2048 and nx not in dist:
                dist[nx] = p + ch
                q.append(nx)
    return ['0' + dist[b] + 'A' for b in range(128)]


_FROM0 = _build_from0()


def _step(cur, target):
    best = _FROM0[target]
    d = target - cur
    if abs(d) + 1 < len(best):
        best = ('+' * d if d >= 0 else '-' * (-d)) + 'A'
    for ops, val in (
        ('*', cur * 2),
        ('**', cur * 4),
        ('/', cur // 2),
        ('//', cur // 4),
        ('///', cur // 8),
    ):
        d2 = target - val
        cand_len = len(ops) + abs(d2) + 1
        if cand_len < len(best):
            best = ops + ('+' * d2 if d2 >= 0 else '-' * (-d2)) + 'A'
    return best


_TABLE = [[_step(i, j) for j in range(128)] for i in range(128)]


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    cur = 0
    tbl = _TABLE
    out = []
    for ch in d:
        b = ord(ch)
        out.append(tbl[cur][b])
        cur = b
    return ''.join(out)


def emit_izeva(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = dyn(left) + '0' + D + '0' + dyn(right) + '.'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@IZV_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    from0_json = json.dumps(_FROM0)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f'const from0 = {from0_json};\n'
        'function mkStep(cur, target) {\n'
        '  let best = from0[target];\n'
        '  const d0 = target - cur;\n'
        '  if (Math.abs(d0) + 1 < best.length) best = (d0 >= 0 ? "+".repeat(d0) : "-".repeat(-d0)) + "A";\n'
        '  const cands = [["*", cur * 2], ["**", cur * 4], ["/", cur >> 1], ["//", cur >> 2], ["///", cur >> 3]];\n'
        '  for (let idx = 0; idx < cands.length; idx++) {\n'
        '    const ops = cands[idx][0], val = cands[idx][1];\n'
        '    const d2 = target - val;\n'
        '    if (ops.length + Math.abs(d2) + 1 < best.length) {\n'
        '      best = ops + (d2 >= 0 ? "+".repeat(d2) : "-".repeat(-d2)) + "A";\n'
        '    }\n'
        '  }\n'
        '  return best;\n'
        '}\n'
        'const tbl = new Array(128);\n'
        'for (let i = 0; i < 128; i++) {\n'
        '  const row = new Array(128);\n'
        '  for (let j = 0; j < 128; j++) row[j] = mkStep(i, j);\n'
        '  tbl[i] = row;\n'
        '}\n'
        f'std.out.puts({json.dumps(left)});\n'
        'let cur = 0;\n'
        'const parts = [];\n'
        'for (let i = 0; i < d.length; i++) {\n'
        '  const b = d.charCodeAt(i);\n'
        '  parts.push(tbl[cur][b]);\n'
        '  cur = b;\n'
        '  if (parts.length >= 65536) { std.out.puts(parts.join("")); parts.length = 0; }\n'
        '}\n'
        'if (parts.length > 0) std.out.puts(parts.join(""));\n'
        f'std.out.puts({json.dumps(right)});\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    from0_json = json.dumps(_FROM0)
    return (
        'import sys\n'
        "d = '__INSERT_TABLE__'\n"
        f'from0 = {from0_json}\n'
        'def _mk(cur, target):\n'
        '    best = from0[target]\n'
        '    d0 = target - cur\n'
        '    if abs(d0) + 1 < len(best):\n'
        '        best = ("+" * d0 if d0 >= 0 else "-" * (-d0)) + "A"\n'
        '    for ops, val in (("*", cur * 2), ("**", cur * 4), ("/", cur // 2), ("//", cur // 4), ("///", cur // 8)):\n'
        '        d2 = target - val\n'
        '        if len(ops) + abs(d2) + 1 < len(best):\n'
        '            best = ops + ("+" * d2 if d2 >= 0 else "-" * (-d2)) + "A"\n'
        '    return best\n'
        'tbl = [[_mk(i, j) for j in range(128)] for i in range(128)]\n'
        f'sys.stdout.write({left!r})\n'
        'cur = 0\n'
        'parts = []\n'
        'for ch in d:\n'
        '    b = ord(ch)\n'
        '    parts.append(tbl[cur][b])\n'
        '    cur = b\n'
        '    if len(parts) >= 65536:\n'
        '        sys.stdout.write("".join(parts))\n'
        '        parts.clear()\n'
        'if parts:\n'
        '    sys.stdout.write("".join(parts))\n'
        f'sys.stdout.write({right!r})\n'
    )


labels = {
    K: [
        'Izeva',
        'Single-accumulator ASCII esolang (+ - * / ^ 0 O A v H z . halt) using stateful delta encoding (2.69x-3.33x) / QuickJS',
    ],
}

wrap = {K: emit_izeva}

bad = {
    K: [
        '?',
        '---A.',
        '   ',
    ]
}


def register(reg):
    tests = [
        (
            'H.',
            'Hello, World!',
        ),
        (
            '+++v.',
            '3\n2\n1\n0\n',
        ),
        (
            '+++^*+O 0++^^*+A.',
            '19!',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80059c_izeva.js'], tests, 'https://esolangs.org/wiki/Izeva')
