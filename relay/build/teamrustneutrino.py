def quote(t):
    assert t.isascii()
    return '"'+t.replace('\\',r'\\').replace('"',r'\x22').replace("'",r'\x27').replace('\n',r'\n').replace('\r',r'\r').replace('\t',r'\t')+"'"
def neutrino(s):
    assert s.endswith('\n') and len(s)>8
    return quote(s[:8:2]+s[8:-1])+'+'+quote(s[1:8:2])
wrap={'neutrino':neutrino}
labels={'neutrino':['Neutrino','Local Rust character-vector subset']}
def register(reg):
    reg('neutrino','teamrustneutrino',[],[
        ('"abc\'+"def\'','adbecf\n'),
        ('"hello\'▲','ifmmp\n'),
        ('"abc\'▼▼','_`a\n'),
        ('"foo\'+"bar\'+"baz\'','fbboaaorz\n')],'github.com/alexander-liao/neutrino/tree/dc869ad3e141e040c183d71c4f096f95ef0628cd')
