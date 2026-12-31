"""Wave 680 Lane 24 (`exp68024`): Refunge (esolangs.org/wiki/Refunge)."""

import json

MARKER = '__INSERT_TABLE__'


class Source(str):
    def __new__(cls, src, raw, k):
        obj = super().__new__(cls, src)
        obj.raw = raw
        obj.k = k
        return obj


def _src(s, raw, k):
    assert isinstance(s, str) and s.isascii()
    assert s.count(MARKER) == 1
    return Source(s, raw, k)


def _split_raw(raw):
    assert raw.count(MARKER) == 1, f'Expected 1 {MARKER}, found {raw.count(MARKER)}'
    return raw.split(MARKER, 1)


def _esc_refunge_chunk(s):
    return s.replace('\\', '\\\\').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')


def _emit_segment(s):
    # Refunge treats `{...}` on a single line cleanly; escape `}` via stringmode `"}"` outside `{...}`.
    out = []
    for seg_i, seg in enumerate(s.split('}')):
        if seg_i > 0:
            out.append('"}",')
        if seg:
            for j in range(0, len(seg), 16000):
                piece = seg[j:j + 16000]
                # Escape backslashes, newlines, tabs, '{' inside `{...}`
                esc = (
                    piece.replace('\\', '\\\\')
                    .replace('\n', '\\n')
                    .replace('\r', '\\r')
                    .replace('\t', '\\t')
                    .replace('{', '\\{')
                )
                out.append(f'{{{esc}}},')
    return ''.join(out)


def emit_refunge(raw):
    pre, post = _split_raw(raw)
    body = _emit_segment(pre) + f'{{{MARKER}}},' + _emit_segment(post) + '@'
    return _src(body + '\n', raw, 'refunge68024')


wrap = {
    'refunge68024': emit_refunge,
}

labels = {
    'refunge68024': ['Refunge', '2D/1D Befunge-derived esolang with {...} literals, (Label) subroutines/variables, call/return, and float stack / CPython WASI'],
}

bad = {
    'refunge68024': [
        '{unclosed literal,@\n',
        '{MissingLabel}c@\n',
    ],
}


def _tests_refunge():
    # 1. Recursive factorial subroutine via (Label) + c + Drawbridge (i) + @
    t1 = (
        '{5}{fact}c.@\n'
        '(fact):1`iv@\n'
        '          >:1-{fact}c*@\n'
    )
    e1 = '120'

    # 2. Label-backed variables (r/w), jump loop (j), call/return (c/@), and Drawbridge (i)
    t2 = (
        '{0}{sum}w{4}{n}w{step}c{sum}r.@\n'
        '(sum){0}(n){0}\n'
        '(step){n}r!i@{sum}r{n}r+{sum}w{n}r1-{n}w{step}j\n'
    )
    e2 = '10'

    # 3. String concatenation ('), equality (=), drawbridge (i), NextLine (n), and float division (/)
    t3 = (
        '{ab}{cd}\'0i{skip},{keep},n\n'
        '5 2/.{ab}{ab}=.@\n'
    )
    e3 = 'abcdkeep2.51'

    raw4 = f'ref{{a}}b\t"1"\n{MARKER}end'
    t4 = emit_refunge(raw4).replace(MARKER, '<TBL>')
    e4 = 'ref{a}b\t"1"\n<TBL>end'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def register(reg):
    reg('refunge68024', 'python', ['-B', '/tools/exp68024a.py', 'refunge68024'], _tests_refunge(), 'https://esolangs.org/wiki/Refunge')


def js_wrap(t):
    pre, post = _split_raw(t)
    out = (
        f'const a = {json.dumps(pre, ensure_ascii=True)};\n'
        f'const m = "{MARKER}";\n'
        f'const b = {json.dumps(post, ensure_ascii=True)};\n'
        'std.out.puts(a + m + b);\n'
    )
    return _src(out, t, 'js')


def py_wrap(t):
    pre, post = _split_raw(t)
    out = (
        'import sys\n'
        f'a = {json.dumps(pre, ensure_ascii=True)}\n'
        f'm = "{MARKER}"\n'
        f'b = {json.dumps(post, ensure_ascii=True)}\n'
        'sys.stdout.write(a + m + b)\n'
    )
    return _src(out, t, 'py')
