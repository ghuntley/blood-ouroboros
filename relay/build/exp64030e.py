import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _qstr(s):
    out = ['"']
    for c in s:
        if c == '"': out.append('\\"')
        elif c == '\\': out.append('\\\\')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif ord(c) < 32 or ord(c) >= 127: out.append('\\x%02x' % ord(c))
        else: out.append(c)
    out.append('"')
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D, 1)
    t = Source(
        f'int main() _Checked {{\n'
        f'  _Unchecked {{\n'
        f'    puts({_qstr(pre)});\n'
        f'    puts("{D}");\n'
        f'    puts({_qstr(post)});\n'
        f'  }}\n'
        f'  return 0;\n'
        f'}}\n'
    )
    t.raw = raw
    assert t.count(D) == 1 and t.isascii()
    return t


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return f"const d='{D}';\nstd.out.puts({json.dumps(s)}.split({json.dumps(mark)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return f"d='{D}'\nprint({repr(s)}.replace({repr(mark)},d),end='')\n"


wrap = {'checkedc64030': emit}
labels = {
    'checkedc64030': [
        'Checked C',
        'Microsoft Checked C (_Checked, _Ptr<T>, _Array_ptr<T> : bounds(lo, hi)) / Python WASM',
    ]
}
tests = [
    (
        'int main() _Checked {\n'
        '  int nums _Checked[4] = { 10, 20, 30, 40 };\n'
        '  _Array_ptr<int> p : bounds(nums, nums + 4) = nums;\n'
        '  int sum = 0;\n'
        '  for (int i = 0; i < 4; i++) sum += *(p + i);\n'
        '  _Ptr<int> head = &nums[2];\n'
        '  _Unchecked { printf("%d:%d", sum, *head); }\n'
        '  return 0;\n'
        '}\n',
        '100:30',
    ),
    (
        'int sum_slice(_Array_ptr<int> a, int n) {\n'
        '  int s = 0;\n'
        '  for (int i = 0; i < n; i++) s += a[i];\n'
        '  return s;\n'
        '}\n'
        'int main() {\n'
        '  int arr _Checked[3] = { 7, 8, 9 };\n'
        '  _Array_ptr<int> sub : count(2) = arr;\n'
        '  printf("SL=%d", sum_slice(sub, 2));\n'
        '  return 0;\n'
        '}\n',
        'SL=15',
    ),
    (
        'int main() {\n'
        '  int v = 42;\n'
        '  _Ptr<int> pv = &v;\n'
        '  printf("V=%d", *pv);\n'
        '  return 0;\n'
        '}\n',
        'V=42',
    ),
    (emit('cc:' + D).replace(D, 'ok'), 'cc:ok'),
]
bad = {
    'checkedc64030': [
        'int main() { int a _Checked[2] = {1, 2}; _Ptr<int> p = &a[0]; return *(p + 1); }\n',
        'int main() { int a _Checked[3] = {1, 2, 3}; _Array_ptr<int> p : bounds(a, a + 2) = a; return *(p + 2); }\n',
        'int main() { int a _Checked[2] = {1, 2}; return a[5]; }\n',
    ]
}


def register(reg):
    reg(
        'checkedc64030',
        'python',
        ['-B', '/tools/exp64030e.py', 'checkedc64030'],
        tests,
        'github.com/Microsoft/checkedc',
    )
