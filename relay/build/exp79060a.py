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

def _escape_shards_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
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
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '["' + _escape_shards_str(left) + '" "' + D + '" "' + _escape_shards_str(right) + '"] | String.Join | Log\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'shards79060': ['shards', 'Fragcolor Shards dataflow scripting language (|, >=, >, String.Join, Math.*, @wire/@mesh/@schedule/@run, Log) / QuickJS WASI'],
}

wrap = {'shards79060': emit}

tests = {
    'shards79060': [
        (
            '// Simple, intuitive data flow\n'
            '"World" >= name\n'
            '["Hello, " name "!\n"] | String.Join | Log\n',
            'Hello, World!\n',
        ),
        (
            '0 >= acc\n'
            'ForRange(From: 1 To: 5 Action: {\n'
            '    >= i\n'
            '    acc | Math.Add(i) > acc\n'
            '})\n'
            'acc | Math.Multiply(2) | ToString | Log\n',
            '30',
        ),
        (
            '7 >= n\n'
            '@wire(check {\n'
            '    n | If(Predicate: { IsMore(5) } Then: { "big" } Else: { "small" }) | Log\n'
            '})\n'
            '@mesh(root)\n'
            '@schedule(root check)\n'
            '@run(root)\n',
            'big',
        ),
    ],
}

bad = {
    'shards79060': '5 >= x\nx | Unknown.Shard | Log\n',
}

def register(reg):
    reg(
        'shards79060',
        'qjs',
        ['--std', '--script', '/tools/exp79060a_shards79060.js'],
        tests['shards79060'],
        'https://github.com/fragcolor-xyz/shards',
    )
