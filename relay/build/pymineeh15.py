from json import dumps

def q(s):
    assert s.endswith('\n')
    return dumps(s[:-1],ensure_ascii=False)

def flopy(s):
    return 'print(' + q(s) + ')\n'

def fernweave(s):
    assert s.endswith('\n')
    t = s[:-1]
    marks = []
    for code in (92,34,39,10,13,9):
        if chr(code) in t:
            marker = '~Fw' + str(code) + '~'
            assert marker not in t
            t = t.replace(chr(code),marker)
            marks.append((marker,code))
    expr = '"' + t + '"'
    for marker, code in marks:
        expr = 'replace(' + expr + ', "' + marker + '", chr(' + str(code) + '))'
    return 'fn main(args) = print(' + expr + ')\n'

wrap = {'flopy':flopy, 'fernweave':fernweave}
labels = {'flopy':['Flo','FoundationINCCorporateTeam/Flo-Lang'], 'fernweave':['Fernweave','llm-generated-lang/fernweave']}
files = {'flopy':'flo_run', 'fernweave':'fernrun'}
samples = {
    'flopy':[('print(6 * 7)','42\n'),('print("ab" + "cd")','abcd\n')],
    'fernweave':[('fn main(args) = print(to_string(6 * 7))','42\n'),('fn twice(n) = n + n\nfn main(args) = print(to_string(twice(9)))','18\n')],
}
def register(reg):
    for id, (label, repo) in labels.items():
        reg(id, 'python', ['-B','/tools/pymineeh15/'+files[id]+'.py'], samples[id], 'github.com/'+repo)
