def etchscript(s):
    assert '"' not in s and r'\n' not in s and r'\t' not in s
    return 'etch "' + s.replace('\n', r'\n') + '";\n'

def hattrick_single(s):
    import teamesod
    t = teamesod.hattrick(s)
    assert t.count('"') == 2 and "'" not in t
    return t.replace('"', "'")

wrap = {'etchscript': etchscript}
labels = {'etchscript':['EtchScript','Nexachromic/etchscript']}
files = {'etchscript':'etchrun'}
samples = {'etchscript': [('x = 7; y = 6; z = x * y; etch z;', '42\n'), ('x = 20; y = 3; z = x + y; etch z;', '23\n')]}
def register(reg):
    for id, (label, repo) in labels.items():
        reg(id, 'python', ['-B','/tools/pymineeh9/'+files[id]+'.py'], samples[id], 'github.com/'+repo)
