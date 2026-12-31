from json import dumps

def q(s):
    assert s.endswith('\n')
    return dumps(s[:-1], ensure_ascii=False)

def emerald(s):
    return 'say ' + q(s) + '\n'

def falasz(s):
    return 'SAY ' + q(s) + '\n'

wrap = {'emerald':emerald, 'falasz':falasz}
labels = {'emerald':['Emerald','hossamalabiad8-gif/Emerald-Programming-Language-'], 'falasz':['Falasz','legeng8901/falasz']}
files = {'emerald':'emerald', 'falasz':'falaszrun'}
samples = {
    'emerald':[('say 6 * 7\n','42\n'),('for i in 1 to 3\n    say "line " & i\n','line 1\nline 2\nline 3\n')],
    'falasz':[('LET x = 7\nSAY x * 6\n','42\n'),('FUNC greet(name)\n    RETURN "Hello, " + name\nEND\nSAY greet("Ada")\n','Hello, Ada\n')],
}
def register(reg):
    for id, (label, repo) in labels.items():
        reg(id, 'python', ['-B','/tools/pymineeh8/'+files[id]+'.py'], samples[id], 'github.com/'+repo)
