import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_meson_writes(s):
    if not s:
        return []
    out = []
    for part in re.split(r"([\x00-\x1f'\\])", s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in "'\\"):
            out.append(f'write_chr({ord(part)})')
        else:
            out.append(f"write_raw('{part}')")
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_meson_writes(a) + [f"write_raw('{D}')"] + _encode_meson_writes(b)
    t = Source("project('passthrough', 'c')\n" + '\n'.join(body) + '\n')
    t.raw = raw
    return t


def _split_for_wrap(t):
    assert t.count(D) == 1
    a, b = t.split(D)
    i = 0
    while f'@@T{i}@@' in a or f'@@T{i}@@' in b:
        i += 1
    tag = f'@@T{i}@@'
    return tag, json.dumps(a + tag + b, ensure_ascii=True)


def js_wrap(t):
    tag, lit = _split_for_wrap(t)
    return f'std.out.puts({lit}.split({json.dumps(tag)}).join("{D}"));\n'


def py_wrap(t):
    tag, lit = _split_for_wrap(t)
    return f'print({lit}.replace({json.dumps(tag)}, "{D}"), end="")\n'


labels = {
    'meson65029': ['Meson', 'Build system specification language with project(), string .format(), dicts and foreach / QuickJS'],
}

wrap = {'meson65029': emit}

bad = [
    b"message('missing project call')\n",
    b"project('bad', 'c')\nmessage(undeclared_meson_var)\n",
    b"project('bad', 'c')\nmessage('unclosed)\n",
]

_TESTS = [
    (
        "project('demo', 'c', version : '1.2')\n"
        "srcs = ['a.c', 'b.c']\n"
        "srcs += 'c.c'\n"
        "message('@0@/@1@'.format(srcs.length(), 'src' / srcs[1]))\n",
        'Message: 3/src/b.c\n',
    ),
    (
        "project('cfg', 'cpp')\n"
        "opts = {'opt': '2', 'lang': 'c++17'}\n"
        "foreach k, v : opts\n"
        "  message('@0@=@1@'.format(k, v))\n"
        "endforeach\n",
        'Message: opt=2\nMessage: lang=c++17\n',
    ),
    (
        "project('math', 'c')\n"
        "acc = 0\n"
        "foreach i : range(1, 6)\n"
        "  if i % 2 == 1\n"
        "    acc += i * i\n"
        "  endif\n"
        "endforeach\n"
        "message(acc)\n",
        'Message: 35\n',
    ),
]


def register(reg):
    reg(
        'meson65029',
        'qjs',
        ['--std', '--script', '/tools/exp65029g_meson65029.js'],
        _TESTS,
        'https://pldb.io/concepts/meson.html',
    )
