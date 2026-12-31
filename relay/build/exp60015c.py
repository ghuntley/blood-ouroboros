import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dlp(s):
    return (
        s.replace('\\', '\\\\')
        .replace("'", "\\'")
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    t = Source(":- object stage.\n  main :- write('" + _esc_dlp(a) + D + _esc_dlp(b) + "').\n:- end object stage.\n")
    t.raw = raw
    return t


def dyn(d, k='dlp60015'):
    return _esc_dlp(d)


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__T0__'
    i = 0
    while m in t:
        i += 1
        m = f'__T{i}__'
    a, b = t.split(D)
    s = Source('std.out.puts(' + json.dumps(a + m + b) + '.split(' + json.dumps(m) + ').join("' + D + '"));\n')
    s.raw = t
    return s


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__T0__'
    i = 0
    while m in t:
        i += 1
        m = f'__T{i}__'
    a, b = t.split(D)
    s = Source('print(' + ascii(a + m + b) + '.replace(' + repr(m) + ', "' + D + '"), end="")\n')
    s.raw = t
    return s


labels = {
    'dlp60015': ['DLP', 'Distributed Logic Programming (objects, var fields, clauses, <- messages) / C WASI']
}

tests = {
    'dlp60015': [
        (
            ':- object counter.\n  var val = 0.\n  inc(N) :- val := val + N.\n  get(X) :- X = val.\n:- end object counter.\n:- object main_obj.\n  main :- new(counter, C), C <- inc(19), C <- inc(23), C <- get(V), writeln(V).\n:- end object main_obj.\n',
            '42\n',
        ),
        (
            ':- object listops.\n  append([], Y, Y).\n  append([H|T], Y, [H|R]) :- append(T, Y, R).\n  main :- append([1,2], [3,4], R), write(R).\n:- end object listops.\n',
            '[1,2,3,4]',
        ),
        (
            ':- object base.\n  greet :- write(\'hi-\').\n:- end object base.\n:- object child : [base].\n  main :- greet, writeln(\'dlp\').\n:- end object child.\n',
            'hi-dlp\n',
        ),
        (
            ':- object esc.\n  main :- write(\'A\\\'B\\\\C\\n\').\n:- end object esc.\n',
            "A'B\\C\n",
        ),
    ]
}

bad = {
    'dlp60015': ':- object bad.\n  main :- fail.\n:- end object bad.\n'
}

wrap = {'dlp60015': emit}

refs = {
    'dlp60015': 'pldb.io/concepts/dlp.html'
}


def register(reg):
    reg('dlp60015', 'exp60015c', [], tests['dlp60015'], refs['dlp60015'])
