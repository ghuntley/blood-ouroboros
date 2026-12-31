import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_hprl_says(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if part == '\n':
            out.append('(nl)')
        elif len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'(put-char {ord(part)})')
        else:
            out.append(f'(say "{part}")')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    forms = _encode_hprl_says(a) + [f'(say "{D}")'] + _encode_hprl_says(b)
    t = Source('(progn\n' + '\n'.join(forms) + ')\n')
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
    'hprl61023': ['HPRL', 'Heuristic Programming and Representation Language (HP Labs 1982) / Python'],
}

wrap = {'hprl61023': emit}

bad = [
    b'(frame-get missing-frame slot)',
    b'(defframe x (a 1)',
    b'(unknown-hprl-form 1)',
]

_TESTS = [
    (
        '(defframe sensor (ako thing) (temp (value 95)) (status (value OK)))\n'
        '(defrule overheat-check\n'
        '  (if (sensor temp > 90))\n'
        '  (then (assert sensor status ALERT)))\n'
        '(defrule alarm\n'
        '  (if (sensor status = ALERT))\n'
        '  (then (say "WARN:") (say "HOT") (nl)))\n'
        '(run-agenda)\n',
        'WARN:HOT\n',
    ),
    (
        '(defframe machine (voltage (value 12)))\n'
        '(defframe pump (ako machine) (flow (value 7)))\n'
        '(say (frame-get pump voltage)) (say "-") (say (frame-get pump flow)) (nl)\n',
        '12-7\n',
    ),
    (
        '(defframe item (val (value 10)))\n'
        '(frame-put item val 42)\n'
        '(say (frame-get item val)) (nl)\n',
        '42\n',
    ),
    (
        emit('HPRL\n__INSERT_TABLE__\nHP\n').replace(D, 'OK'),
        'HPRL\nOK\nHP\n',
    ),
]


def register(reg):
    reg(
        'hprl61023',
        'python',
        ['-B', '/tools/exp61023f.py', 'hprl61023'],
        _TESTS,
        'pldb.io/concepts/hprl.html',
    )
