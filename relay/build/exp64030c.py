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
        f'%% machine emit_fsm;\n'
        f'%% write data;\n'
        f'int main() {{\n'
        f'  int cs, ok = 0;\n'
        f'  char *p = "go";\n'
        f'  %%{{\n'
        f'    main := "go" @{{ ok = 1; fbreak; }};\n'
        f'    write init;\n'
        f'    write exec;\n'
        f'  }}%%\n'
        f'  if (ok) {{\n'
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


wrap = {'ragel64030': emit}
labels = {
    'ragel64030': [
        'Ragel',
        'Ragel state machine compiler language (%%{ machine; write init/exec; }%%) / QuickJS',
    ]
}
tests = [
    (
        '%% machine foo;\n'
        '%% write data;\n'
        'int main() {\n'
        '  int cs, res = 0;\n'
        '  char *p = "hello";\n'
        '  %%{\n'
        '    main := [a-z]+ 0 @{ res = 1; fbreak; };\n'
        '    write init;\n'
        '    write exec;\n'
        '  }%%\n'
        '  printf("exec=%d", res);\n'
        '  return 0;\n'
        '}\n',
        'exec=1',
    ),
    (
        '%% machine reject_test;\n'
        'int main() {\n'
        '  int cs, res = 0;\n'
        '  char *p = "ab9";\n'
        '  %%{\n'
        '    main := [a-z]+ 0 @{ res = 1; };\n'
        '    write init;\n'
        '    write exec;\n'
        '  }%%\n'
        '  printf("match=%d", res);\n'
        '  return 0;\n'
        '}\n',
        'match=0',
    ),
    (
        '%% machine digits;\n'
        'int main() {\n'
        '  int cs, cnt = 0, done = 0;\n'
        '  char *p = "1234";\n'
        '  %%{\n'
        '    action bump { cnt++; }\n'
        '    d = [0-9] @bump;\n'
        '    main := d+ 0 @{ done = 1; };\n'
        '    write init;\n'
        '    write exec;\n'
        '  }%%\n'
        '  printf("%d:%d", cnt, done);\n'
        '  return 0;\n'
        '}\n',
        '4:1',
    ),
    (emit('ragel:' + D).replace(D, 'ok'), 'ragel:ok'),
]
bad = {
    'ragel64030': [
        'int main() { %%{ write exec; }%% return 0; }\n',
        '%%{ main := undefined_sub; }%%\nint main() { return 0; }\n',
        'void foo() { puts("no main"); }\n',
    ]
}


def register(reg):
    reg(
        'ragel64030',
        'qjs',
        ['--std', '--script', '/tools/exp64030c_ragel.js'],
        tests,
        'colm.net/open-source/ragel',
    )
