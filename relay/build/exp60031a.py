import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _ada_expr(s):
    if not s:
        return '""'
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126:
            buf.append('""' if ch == '"' else ch)
        else:
            if buf:
                parts.append('"' + ''.join(buf) + '"')
                buf = []
            if o == 10:
                parts.append('ASCII.LF')
            elif o == 13:
                parts.append('ASCII.CR')
            elif o == 9:
                parts.append('ASCII.HT')
            else:
                parts.append(f"Character'Val({o})")
    if buf:
        parts.append('"' + ''.join(buf) + '"')
    return ' & '.join(parts)


def _emit_puts(s):
    if not s:
        return ''
    out = []
    step = 32768
    for i in range(0, len(s), step):
        out.append('  Text_IO.Put(' + _ada_expr(s[i:i + step]) + ');\n')
    return ''.join(out)


def adaplex_emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        'begin\n'
        + _emit_puts(left)
        + '  Text_IO.Put("' + D + '");\n'
        + _emit_puts(right)
        + 'end;\n'
    )
    src = Source(code)
    src.raw = raw
    return src


def py_wrap(t):
    m = '__EXP60031_D__'
    while m in t:
        m = '_' + m + '_'
    s = t.replace(D, m)
    return "d='__INSERT_TABLE__'\nprint(" + json.dumps(s) + ".replace(" + json.dumps(m) + ",d),end='')\n"


def js_wrap(t):
    m = '__EXP60031_D__'
    while m in t:
        m = '_' + m + '_'
    s = t.replace(D, m)
    return "const d='__INSERT_TABLE__';std.out.puts(" + json.dumps(s) + ".split(" + json.dumps(m) + ").join(d));\n"


wrap = {'adaplex60031': adaplex_emit}
labels = {'adaplex60031': ['Adaplex', 'Ada + DAPLEX functional entity database subset / CPython WASI']}

tests = [
    (
        """DECLARE DEPT ENTITY
DECLARE DName (DEPT) -> STRING
DECLARE EMP ENTITY
DECLARE EName (EMP) -> STRING
DECLARE Dept (EMP) -> DEPT
DECLARE Salary (EMP) -> INTEGER
declare
  R : DEPT;
  S : DEPT;
  E1 : EMP;
  E2 : EMP;
  E3 : EMP;
  Total : INTEGER := 0;
begin
  R := new DEPT(DName => "Research");
  S := new DEPT(DName => "Sales");
  E1 := new EMP(EName => "Ada", Dept => R, Salary => 30);
  E2 := new EMP(EName => "Bob", Dept => S, Salary => 99);
  E3 := new EMP(EName => "Cay", Dept => R, Salary => 12);
  for E in EMP loop
    if Dept(E) = R then
      Text_IO.Put(EName(E) & ":");
      Total := Total + Salary(E);
    end if;
  end loop;
  Text_IO.Put(Integer'Image(Total));
end;
""",
        'Ada:Cay: 42',
    ),
    (
        """DECLARE ITEM ENTITY
DECLARE Tag (ITEM) -> STRING
DECLARE Cost (ITEM) -> INTEGER
declare
  A : ITEM;
  B : ITEM;
  C : ITEM;
begin
  A := new ITEM(Tag => "x", Cost => 10);
  B := new ITEM(Tag => "y", Cost => 25);
  C := new ITEM(Tag => "z", Cost => 40);
  Cost(A) := Cost(A) + 5;
  Text_IO.Put(Integer'Image(Count(X in ITEM where Cost(X) >= 15)));
  Text_IO.Put(":");
  Text_IO.Put(Integer'Image(Sum(Cost(X) for X in ITEM where Cost(X) > 10)));
end;
""",
        ' 3: 80',
    ),
    (
        """DECLARE TEAM ENTITY
DECLARE Title (TEAM) -> STRING
DECLARE MEMBER ENTITY
DECLARE Home (MEMBER) -> TEAM
DECLARE Score (MEMBER) -> INTEGER
declare
  T : TEAM;
  M1 : MEMBER;
  M2 : MEMBER;
begin
  T := new TEAM(Title => "Core");
  M1 := new MEMBER(Home => T, Score => 6);
  M2 := new MEMBER(Home => T, Score => 7);
  for each M in MEMBER where Score(M) > 6 loop
    Text_IO.Put_Line(Title(Home(M)) & ":" & Integer'Image(Score(M)));
  end loop;
end;
""",
        'Core: 7\n',
    ),
]

bad = {
    'adaplex60031': """DECLARE EMP ENTITY
DECLARE Salary (EMP) -> INTEGER
declare
  E : EMP;
begin
  E := new EMP(Salary => "not_an_int");
end;
"""
}


def register(reg):
    reg('adaplex60031', 'python', ['-B', '/tools/exp60031a.py', 'adaplex60031'], tests, 'pldb.io/concepts/adaplex.html')
