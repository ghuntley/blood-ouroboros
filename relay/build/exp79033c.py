D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_alya_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '{': out.append('\\{')
        elif c == '}': out.append('\\}')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii() and raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_alya_str(left) + D + _escape_alya_str(right) + '"\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'alya79033': ['alya', 'Alya imperative/struct language (struct, function, if/elif/else/end, for-in, map, ??, try/catch, say) / QuickJS WASI'],
}

wrap = {'alya79033': emit}

tests = {
    'alya79033': [
        (
            'struct Player\n'
            '    name\n'
            '    score\n'
            'end\n\n'
            'function rank_player(p)\n'
            '    if p.score >= 90\n'
            '        return "Master"\n'
            '    elif p.score >= 75\n'
            '        return "Expert"\n'
            '    else\n'
            '        return "Challenger"\n'
            '    end\n'
            'end\n\n'
            'let team = [\n'
            '    Player { name: "Alice", score: 95 },\n'
            '    Player { name: "Bob", score: 82 }\n'
            ']\n\n'
            'for member in team\n'
            '    let tier = rank_player(member)\n'
            '    say "Player {member.name} scored {member.score} pts -> [{tier}]"\n'
            'end\n',
            'Player Alice scored 95 pts -> [Master]\nPlayer Bob scored 82 pts -> [Expert]\n',
        ),
        (
            'function fib(n)\n'
            '    if n <= 1\n'
            '        return n\n'
            '    end\n'
            '    return fib(n - 1) + fib(n - 2)\n'
            'end\n\n'
            'let fallback = null ?? 7\n'
            'say "fib({fallback})={fib(fallback)}"\n',
            'fib(7)=13\n',
        ),
        (
            'let m = map()\n'
            'm["a"] = 6\n'
            'm["b"] = 7\n'
            'let res = 0\n'
            'try\n'
            '    let z = 10 / 0\n'
            '    res = z\n'
            'catch err\n'
            '    res = m["a"] * m["b"]\n'
            'end\n'
            'say "res={res}"\n',
            'res=42\n',
        ),
    ],
}

bad = {
    'alya79033': 'if 1 > 0\n  say "unclosed"\n',
}


def register(reg):
    reg(
        'alya79033',
        'qjs',
        ['--std', '--script', '/tools/exp79033c_alya79033.js'],
        tests['alya79033'],
        'github.com/alya-lang/alya',
    )
