import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_sam76(s):
    return (
        s.replace('\\', '\\\\')
        .replace('/', '\\/')
        .replace('!', '\\!')
        .replace('%', '\\%')
        .replace('&', '\\&')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    t = Source('%os,!' + _esc_sam76(a) + D + _esc_sam76(b) + '//')
    t.raw = raw
    return t


def dyn(d, k='sam7660015'):
    return _esc_sam76(d)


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
    'sam7660015': ['SAM76', 'TRAC-derived string and macro processor (dt, pt, ft, os, arithmetic) / C WASI']
}

tests = {
    'sam7660015': [
        (
            '%dt,fact,!%eq,A,0,1,\\!%mu,A,%ft,fact,%su,A,1\\\\\\/\\\\\\/\\\\\\/\\/\\///%pt,fact,A/%os,%ft,fact,5//',
            '120',
        ),
        (
            '%dt,A,AN APPLE/%os,%ft,A//',
            'AN APPLE',
        ),
        (
            '%os,%ad,%mu,6,6/,%su,10,4///',
            '42',
        ),
        (
            '%os,!A\\/B\\!C\\%D\\&E\\n//',
            'A/B!C%D&E\n',
        ),
    ]
}

bad = {
    'sam7660015': '%unknownfn,1,2/'
}

wrap = {'sam7660015': emit}

refs = {
    'sam7660015': 'web.archive.org/web/20160203211054/https://en.wikipedia.org/wiki/SAM76'
}


def register(reg):
    reg('sam7660015', 'exp60015d', [], tests['sam7660015'], refs['sam7660015'])
