import re

def hapy(s):
    assert s.endswith('\n') and '<<<|' not in s and '|>>>' not in s
    parts = re.split(r'([{}#])', s[:-1])
    args = ['chr(' + str(ord(x)) + ')' if i % 2 else '"' + x.replace('\\','\\\\').replace('"','\\"') + '"' for i,x in enumerate(parts)]
    return 'nuna(' + ' + '.join(args) + ');\n'

wrap = {'hapy':hapy}
labels = {'hapy':['Hapy','hapy-lang/hapy']}
files = {'hapy':'hapyrun'}
samples = {'hapy':[
    ('ayyana ninki(x){ dawo x * 2; }; nuna(ninki(21));','42\n'),
    ('ayyana muje(){ nuna("Sannu"); }; muje();','Sannu\n'),
]}
def register(reg):
    for id, (label, repo) in labels.items():
        reg(id, 'python', ['-B','/tools/pymineeh12/'+files[id]+'.py'], samples[id], 'github.com/'+repo)
