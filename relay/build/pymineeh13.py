from json import dumps

def fathom(s):
    assert s.endswith('\n')
    t = s[:-1]
    marks = []
    for code in (123,125,34,39,92,10):
        if chr(code) in t:
            mark = '~FT' + str(code) + '~'
            assert mark not in t
            t = t.replace(chr(code), mark)
            marks.append((mark,code))
    expr = "'" + dumps(t,ensure_ascii=False)[1:-1] + "'"
    for mark, code in marks:
        expr = "replace(" + expr + ", '" + mark + "', character(" + str(code) + "))"
    return 'say ' + expr + '\n'

wrap = {'fathom':fathom}
labels = {'fathom':['Fathom','Hepzibha24/fathom']}
files = {'fathom':'frun'}
samples = {'fathom':[
    ('say 6 * 7\n','42\n'),
    ('repeat 2 times:\n    say "yes"\n','yes\nyes\n'),
]}
def register(reg):
    for id, (label, repo) in labels.items():
        reg(id, 'python', ['-B','/tools/pymineeh13/'+files[id]+'.py'], samples[id], 'github.com/'+repo)
