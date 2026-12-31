from json import dumps

def evane(s):
    assert s.endswith('\n')
    escapes = {ord(c): '\\x%02x'%ord(c) for c in '"\'|\\\r\n\t'}
    body = s[:-1].translate(escapes).replace('    ',r'\x20\x20\x20\x20')
    return "output('" + body + "')\n"

def fluxad(s):
    assert s.endswith('\n') and not any(c in s[:-1] for c in ['"', '\n', '    '])
    return 'show "' + s[:-1] + '";\n'

def grimbly(s):
    assert s.endswith('\n') and '|' not in s
    return dumps(['print|char|' + s[:-1], 'exit'],ensure_ascii=False).replace('|',r'\u007c') + '\n'

wrap = {'evane':evane,'fluxad':fluxad,'grimbly':grimbly}
labels = {'evane':['E (evantherecoder)','evantherecoder/e-programming-language'], 'fluxad':['Flux (Aditya)','adityadasch/Flux-ProgrammingLang'], 'grimbly':['Grimbly','harold1970/grimbly']}
files = {'evane':'erun', 'fluxad':'fluxrun', 'grimbly':'grun'}
samples = {
    'evane':[('let x = 7\noutput(x * 6)\n','42\n'),('let s = "ab"\noutput(s + "cd")\n','abcd\n')],
    'fluxad':[('int x = 7;\nshow x;\n','7\n'),('int a = 5;\nint b = 3;\nint c = a + b;\nshow c;\n','8\n')],
    'grimbly':[('["ld|int|a|17","ld|int|b|25","add|c|a|b","print|var|c","exit"]','42\n'),('["ld|char|x|hello","print|var|x","exit"]','hello\n')],
}
def register(reg):
    for id, (label, repo) in labels.items():
        reg(id, 'python', ['-B','/tools/pymineeh17/'+files[id]+'.py'], samples[id], 'github.com/'+repo)
