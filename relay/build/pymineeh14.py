from json import dumps

def gk(s):
    assert s.endswith('\n')
    return 'print ' + dumps(s[:-1], ensure_ascii=False) + '\n'

wrap = {'gk':gk}
labels = {'gk':['gk','kukrejaagirish/gk']}
files = {'gk':'gkrun'}
samples = {'gk':[
    ('let x = 6\nprint x * 7\n','42\n'),
    ('let s = "hi"\nprint s + "!"\n','hi!\n'),
]}
def register(reg):
    for id, (label, repo) in labels.items():
        reg(id, 'python', ['-B','/tools/pymineeh14/'+files[id]+'.py'], samples[id], 'github.com/'+repo)
