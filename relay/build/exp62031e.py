import json

D = '__INSERT_TABLE__'
K = 'rason62031'
REF = 'pldb.io/concepts/rason.html'

class Source(str):
    pass

def _emit_chunks(s):
    return [json.dumps(s[i:i + 65536]) for i in range(0, len(s), 65536)]

def emit_rason(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    items = _emit_chunks(pre) + [f'<<<{D}>>>'] + _emit_chunks(post)
    src = Source('{"emitraw": [' + ', '.join(items) + ']}\n')
    src.raw = raw
    return src

labels = {
    K: ['rason', 'Frontline Systems 2015 JSON mathematical optimization modeling DSL (variables, constraints, objective) / CPython WASI'],
}

wrap = {K: emit_rason}

tests = [
    (
        '{\n'
        '  variables: { x: { value: 0, lower: 0 }, y: { value: 0, lower: 0 } },\n'
        '  constraints: {\n'
        '    c1: { upper: 10, formula: "x + y" },\n'
        '    c2: { upper: 12, formula: "2*x + y" }\n'
        '  },\n'
        '  objective: { profit: { type: "maximize", formula: "3*x + 2*y" } }\n'
        '}\n',
        '{"status": "Optimal", "variables": {"x": {"finalValue": 2}, "y": {"finalValue": 8}}, "objective": {"profit": {"finalValue": 22}}}\n',
    ),
    (
        '{\n'
        '  variables: { x: { value: 0 }, y: { value: 0 } },\n'
        '  data: { px: [1, 5], py: [2, 6] },\n'
        '  constraints: { c: { upper: 0, formula: "sqrt((x - px)^2 + (y - py)^2) - 5" } },\n'
        '  objective: { obj: { type: "minimize", formula: "(x - 3)^2 + (y - 4)^2" } }\n'
        '}\n',
        '{"status": "Optimal", "variables": {"x": {"finalValue": 3}, "y": {"finalValue": 4}}, "objective": {"obj": {"finalValue": 0}}}\n',
    ),
    (
        '{\n'
        '  "variables": { "a": { "value": 1, "lower": 2, "upper": 10 } },\n'
        '  "constraints": { "c": { "lower": 6, "formula": "2 * a" } },\n'
        '  "objective": { "cost": { "type": "minimize", "formula": "5 * a" } }\n'
        '}\n',
        '{"status": "Optimal", "variables": {"a": {"finalValue": 3}}, "objective": {"cost": {"finalValue": 15}}}\n',
    ),
]

bad = {
    K: [
        '{"variables": {"x": {"lower": 5}}, "constraints": {"c": {"upper": 2, "formula": "x"}}, "objective": {"o": {"type": "minimize", "formula": "x"}}}',
        '{"not_a_model": 1}',
        '{bad json',
    ]
}

def register(reg):
    reg(K, 'python', ['-B', '/tools/exp62031b.py', K], tests, REF)

def js_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"const d = '{D}';\nstd.out.puts({body}.replaceAll({json.dumps(mark)}, d));\n"

def py_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"d = '{D}'\nprint({body}.replace({json.dumps(mark)}, d), end='')\n"
