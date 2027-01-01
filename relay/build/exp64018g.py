import json

D = '__INSERT_TABLE__'
K = 'mysql64018'
REF = 'pldb.io/concepts/mysql.html'

class Source(str):
    pass

def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\': out.append('\\\\')
        elif ch == "'": out.append("\\'")
        elif ch == '\n': out.append('\\n')
        elif ch == '\r': out.append('\\r')
        elif ch == '\t': out.append('\\t')
        elif o == 0: out.append('\\0')
        elif ch in '<>': out.append(f'\\x{o:02x}')
        elif 32 <= o <= 126: out.append(ch)
        else: out.append(f'\\x{o:02x}')
    return ''.join(out)

def _emit_chunks(s):
    return [f"DO PRINT_RAW('{_esc(s[i:i + 65536])}')" for i in range(0, len(s), 65536)]

def emit_mysql(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    stmts = _emit_chunks(pre) + [f'DO PRINT_RAW(<<<{D}>>>)'] + _emit_chunks(post)
    src = Source(';\n'.join(stmts) + ';\n')
    src.raw = raw
    return src

labels = {
    K: ['MySQL', 'MySQL procedural SQL dialect (DELIMITER, CREATE PROCEDURE, DECLARE, SET @var, IF/WHILE, GROUP_CONCAT, DO) / CPython WASI'],
}

wrap = {K: emit_mysql}

tests = [
    (
        'DELIMITER $$\n'
        'CREATE PROCEDURE Bonus(IN yrs INT, OUT tag VARCHAR(30))\n'
        'BEGIN\n'
        '  IF yrs >= 8 THEN SET tag = \'Tier1\';\n'
        '  ELSEIF yrs >= 4 THEN SET tag = \'Tier2\';\n'
        '  ELSE SET tag = \'Tier3\';\n'
        '  END IF;\n'
        'END$$\n'
        'DELIMITER ;\n'
        'CALL Bonus(6, @cat);\n'
        'SELECT CONCAT(\'Cat=\', @cat);\n',
        'Cat=Tier2\n',
    ),
    (
        'CREATE TABLE emp (id INT AUTO_INCREMENT, dept VARCHAR(10), sal INT);\n'
        'INSERT INTO emp (dept, sal) VALUES (\'eng\', 100), (\'eng\', 150), (\'ops\', 80);\n'
        'SELECT dept, SUM(sal), GROUP_CONCAT(id ORDER BY id SEPARATOR \'-\') FROM emp GROUP BY dept ORDER BY dept ASC;\n',
        'eng\t250\t1-2\nops\t80\t3\n',
    ),
    (
        'DELIMITER $$\n'
        'CREATE PROCEDURE SumTo(IN n INT, OUT ans INT)\n'
        'BEGIN\n'
        '  DECLARE i INT DEFAULT 1;\n'
        '  DECLARE acc INT DEFAULT 0;\n'
        '  WHILE i <= n DO\n'
        '    SET acc = acc + i;\n'
        '    SET i = i + 1;\n'
        '  END WHILE;\n'
        '  SET ans = acc;\n'
        'END$$\n'
        'DELIMITER ;\n'
        'CALL SumTo(5, @res);\n'
        'SELECT CONCAT(\'Sum=\', @res);\n',
        'Sum=15\n',
    ),
]

bad = {
    K: [
        'CALL MissingProc(1);',
        'SELECT 1 / 0;',
        'SELECT * FROM missing_tbl;',
    ]
}

def register(reg):
    reg(K, 'python', ['-B', '/tools/exp64018b.py', K], tests, REF)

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
