D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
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


def _escape_glyph_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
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


def emit_glyphlang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        '! main(): str {\n'
        '  $ p = "' + _escape_glyph_str(left) + '"\n'
        '  $ t = "' + D + '"\n'
        '  $ s = "' + _escape_glyph_str(right) + '"\n'
        '  > p + t + s\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_noconsole(raw):
    assert raw.count(D) == 1 and raw.isascii()
    assert raw.endswith('\n')
    lines = raw.split('\n')[:-1]
    out_lines = []
    mem_idx = 0
    for ln in lines:
        if D in ln:
            assert ln == D or (
                ln == ln.strip()
                and 'say' not in ln
                and 'remember' not in ln
                and 'recall' not in ln
            )
            out_lines.append('say ' + ln)
        elif ln != ln.strip() or any(kw in ln for kw in ('say', 'remember', 'recall')):
            assert 'store' not in ln
            out_lines.append('store ' + ln)
            out_lines.append('say remember ' + str(mem_idx))
            mem_idx += 1
        else:
            out_lines.append('say ' + ln)
    prog = '\n'.join(out_lines) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'glyphlang77042': ['GlyphLang', 'AI-first symbolic backend language (types :, vars $, functions/CLI !, routes @, return >, match, async/await) / QuickJS WASI'],
    'noconsole77042': ['A Simple Language With A Console Except There Is No Console', 'Total sequential memory-and-label esolang (say, store, label, forget, remember, recall, tell) / QuickJS WASI'],
}

wrap = {
    'glyphlang77042': emit_glyphlang,
    'noconsole77042': emit_noconsole,
}

tests = {
    'glyphlang77042': [
        (
            '! doubleAll(nums: [int]): [int] {\n'
            '  $ out = []\n'
            '  for n in nums {\n'
            '    if n > 1 {\n'
            '      out = append(out, n * 2)\n'
            '    } else {\n'
            '      out = append(out, n)\n'
            '    }\n'
            '  }\n'
            '  > out\n'
            '}\n\n'
            '! main(): str {\n'
            '  $ res = doubleAll([1, 2, 3])\n'
            '  > str(res[0]) + "," + str(res[1]) + "," + str(res[2])\n'
            '}\n',
            '1,4,6',
        ),
        (
            ': StatusResp {\n'
            '  code: int!\n'
            '  message: str!\n'
            '}\n\n'
            '@ GET /status/:code -> StatusResp {\n'
            '  $ code = 503\n'
            '  $ result = match code {\n'
            '    200 => "OK"\n'
            '    404 => "Not Found"\n'
            '    n when n >= 500 => "Server Error"\n'
            '    _ => "Unknown"\n'
            '  }\n'
            '  > {code: code, message: result}\n'
            '}\n',
            '{"code":503,"message":"Server Error"}',
        ),
        (
            '! identity<T>(x: T): T {\n'
            '  > x\n'
            '}\n\n'
            '$ f = async {\n'
            '  $ a = 10\n'
            '  $ b = 20\n'
            '  > a + b\n'
            '}\n'
            '$ val = await f\n'
            '> identity(str(val)) + "!"\n',
            '30!',
        ),
    ],
    'noconsole77042': [
        (
            'say Hello, World!\n',
            'Hello, World!\n',
        ),
        (
            'store alpha\n'
            'label first\n'
            'store beta\n'
            'label second\n'
            'say recall first\n'
            'say remember 1\n',
            'alpha\nbeta\n',
        ),
        (
            'store one\n'
            'label k1\n'
            'store two\n'
            'label k2\n'
            'forget\n'
            'say remember last\n'
            'forget all\n'
            'store done\n'
            'say remember 0\n',
            'one\ndone\n',
        ),
    ],
}

bad = {
    'glyphlang77042': (
        '@ GET /broken {\n'
        '  $ x = unknown_var + 1\n'
        '  > x\n'
        '}\n'
    ),
    'noconsole77042': (
        'store ok\n'
        'label present\n'
        'say recall missing_label\n'
    ),
}


def register(reg):
    reg(
        'glyphlang77042',
        'qjs',
        ['--std', '--script', '/tools/exp77042a_glyphlang77042.js'],
        tests['glyphlang77042'],
        'github.com/GlyphLang/GlyphLang',
    )
    reg(
        'noconsole77042',
        'qjs',
        ['--std', '--script', '/tools/exp77042a_noconsole77042.js'],
        tests['noconsole77042'],
        'esolangs.org/wiki/A_Simple_Language_With_A_Console_Except_There_Is_No_Console',
    )
