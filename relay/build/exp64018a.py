import json

D = '__INSERT_TABLE__'
K = 'powershell64018'
REF = 'pldb.io/concepts/powershell.html'

class Source(str):
    pass

def _ps_sq(s):
    return "'" + s.replace("'", "''") + "'"

def _emit_chunks(s):
    return [f"[Console]::Write({_ps_sq(s[i:i + 65536])})" for i in range(0, len(s), 65536)]

def emit_powershell(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    parts = _emit_chunks(pre) + [f"[Console]::Write('{D}')"] + _emit_chunks(post)
    src = Source('; '.join(parts) + '\n')
    src.raw = raw
    return src

labels = {
    K: ['PowerShell', 'Microsoft 2006 object-pipeline shell scripting language ($var, | ForEach-Object, Where-Object, function) / QuickJS'],
}

wrap = {K: emit_powershell}

tests = [
    (
        '$nums = 1..5 | Where-Object { $_ % 2 -eq 1 } | ForEach-Object { $_ * $_ }\n'
        '$sum = 0\n'
        'foreach ($x in $nums) { $sum += $x }\n'
        'Write-Host "Sum=$sum"\n',
        'Sum=35\n',
    ),
    (
        'function Fact($n) {\n'
        '  if ($n -le 1) { return 1 }\n'
        '  return $n * (Fact ($n - 1))\n'
        '}\n'
        '$r = Fact 5\n'
        '[Console]::WriteLine("Fact=$r")\n',
        'Fact=120\n',
    ),
    (
        '$i = 3\n'
        'while ($i -gt 0) {\n'
        '  [Console]::Write("$i ")\n'
        '  $i -= 1\n'
        '}\n'
        'Write-Host "go"\n',
        '3 2 1 go\n',
    ),
]

bad = {
    K: [
        'throw "powershell boom"',
        'Unknown-Cmdlet 1',
        'if (1 -eq 1 { Write-Host 1 }',
    ]
}

def register(reg):
    reg(K, 'qjs', ['--std', '--script', f'/tools/exp64018a_{K}.js'], tests, REF)

def js_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"const d = '{D}';\nstd.out.puts({body}.split({json.dumps(mark)}).join(d));\n"

def py_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"d = '{D}'\nprint({body}.replace({json.dumps(mark)}, d), end='')\n"
