import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_pclos_princs(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if part == '\n':
            out.append('(terpri)')
        elif len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'(write-char {ord(part)})')
        else:
            out.append(f'(princ "{part}")')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    forms = _encode_pclos_princs(a) + [f'(princ "{D}")'] + _encode_pclos_princs(b)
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
    'pclos62025': ['PCLOS', 'Persistent CLOS via Metaobject Protocol (Paepcke 1993) / Python'],
}

wrap = {'pclos62025': emit}

bad = [
    b'(make-instance \'missing-class)',
    b'(princ (/ 1 0))',
    b'(defclass bad () ((x :initarg :x))',
]

_TESTS = [
    (
        '(defclass employee ()\n'
        '  ((name :initarg :name :accessor employee-name)\n'
        '   (age  :initarg :age  :accessor employee-age))\n'
        '  (:metaclass pclos-class))\n'
        '(with-pclos-database ("/db/emp")\n'
        '  (defvar *e* (make-instance \'employee :name "Alice" :age 30))\n'
        '  (setf (employee-age *e*) (+ (employee-age *e*) 1)))\n'
        '(with-pclos-database ("/db/emp")\n'
        '  (princ (employee-name *e*)) (princ ":") (princ (employee-age *e*)) (terpri))\n',
        'Alice:31\n',
    ),
    (
        '(defclass account () ((bal :initarg :bal :accessor bal)))\n'
        '(defclass savings (account) ((rate :initarg :rate :accessor rate)))\n'
        '(defmethod total ((a account)) (bal a))\n'
        '(defmethod total ((s savings)) (+ (bal s) (rate s)))\n'
        '(let ((s (make-instance \'savings :bal 100 :rate 5)))\n'
        '  (princ (total s)) (terpri))\n',
        '105\n',
    ),
    (
        '(defclass box () ((v :initarg :v :initform 0)))\n'
        '(let ((b (make-instance \'box)))\n'
        '  (setf (slot-value b \'v) 42)\n'
        '  (princ (slot-value b \'v)) (terpri))\n',
        '42\n',
    ),
    (
        emit('PCLOS\n__INSERT_TABLE__\nMOP\n').replace(D, 'DB'),
        'PCLOS\nDB\nMOP\n',
    ),
]


def register(reg):
    reg(
        'pclos62025',
        'python',
        ['-B', '/tools/exp62025h.py', 'pclos62025'],
        _TESTS,
        'pldb.io/concepts/pclos.html',
    )
