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

def _emit_cam_cmds(text):
    cmds = []
    lines = text.split('\n')
    for idx, seg in enumerate(lines):
        if seg:
            for j in range(0, len(seg), 8192):
                cmds.append("rephrase out to '" + seg[j:j+8192] + "'")
        if idx < len(lines) - 1:
            cmds.append("collect '' in out")
    return cmds

def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    cmds = _emit_cam_cmds(left) + ["rephrase out to '" + D + "'"] + _emit_cam_cmds(right)
    body = [cmds[0]] + ['and ' + c for c in cmds[1:]]
    prog = (
        "Mission 'Relay'\n\n"
        "This is to be done immediately:\n"
        "As security guard\n"
        "paint out as sentence\n"
        "and as playwright\n"
        + '\n'.join(body) + '\n'
        "and return after having done so.\n"
    )
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'camouflage76002': ['Camouflage', 'Benedict Roeser Camouflage v0.2.1 disguise-mode language (Mission, As security guard/playwright/ghost, paint, collect, rephrase) / QuickJS WASI'],
}

wrap = {'camouflage76002': emit}

tests = {
    'camouflage76002': [
        (
            "Mission 'Hello World!'\n\nThis is to be done immediately:\n\nAs security guard\npaint a random sentence as sentence\n\nand as playwright\ncollect 'Hello World!' in a random sentence\n\nand as ghost\ncollect 'random stuff' in a random sentence\nand return after having done so.\n",
            'Hello World!\n',
        ),
        (
            "Mission 'Lists and Compare'\n\nThis must not be done under any circumstances:\nAs ghost\npaint ignored as sentence\nand rephrase ignored to 'comment page'\nand return after having done so.\n\nThis is to be done immediately:\nAs security guard\npaint books\nand paint msg as sentence\nand paint shelf as storage for books\nand collect 4 books on shelf\nand count all books on shelf\nand compare the result with 4\nand as playwright\nrephrase msg to 'ok' on success\nand return after having done so.\n",
            'ok',
        ),
        (
            "Mission 'Two Pages'\n\nThis has to be done immediately:\nAs security guard\npaint a as sentence\nand as playwright\nrephrase a to 'A'\nbut as ghost\ncollect 'hidden' in a\nand return after having done so.\n\nThis has to be done immediately:\nAs playwright\nrephrase a to 'B'\nand return after having done so.\n",
            'AB',
        ),
    ],
}

bad = {
    'camouflage76002': "Mission 'Bad'\n\nThis is to be done immediately:\nAs ghost\npaint x as number\nand as ghost\ncollect 1 in x\nand return after having done so.\n",
}

def register(reg):
    reg(
        'camouflage76002',
        'qjs',
        ['--std', '--script', '/tools/exp76002a_camouflage76002.js'],
        tests['camouflage76002'],
        'esolangs.org/wiki/Camouflage',
    )
