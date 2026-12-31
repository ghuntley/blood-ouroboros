from json import dumps

def eien(s):
    assert s.endswith('\n') and '\n' not in s[:-1]
    parts = s[:-1].split('"')
    code = ['main:', 'move "' + parts[0] + '" r0']
    for part in parts[1:]:
        code.append('''smgr '"' r0''')
        if part:
            code.append('smgr "' + part + '" r0')
    return '\n'.join(code) + '\nsysc "print"\nhalt\n'

def g2(s):
    assert s.endswith('\n') and '~G2~' not in s
    payload = dumps(s[:-1].replace('{','~G2~'),ensure_ascii=False)
    return 'let r = print(replace(' + payload + ', "~G2~", "{"))\n'

wrap={'eien':eien,'g2':g2}
labels={'eien':['Eien','dragon-hex/eien-lang'],'g2':['G2','BaraaByte/G2']}
files={'eien':'eienrun','g2':'g2run'}
samples={'eien':[('main:\nmove 7 r0\nmul 6 r0\nsysc "print"\nhalt','42\n'),('main:\nmove "alpha" r0\nsmgr "bet" r0\nsysc "print"','alphabet\n')],
         'g2':[('let x = 42\nlet v = print(x)','42\n'),('let v = print(upper("onetwo"))','ONETWO\n')]}

def register(reg):
    for id, (label, repo) in labels.items():
        reg(id, 'python', ['-B','/tools/pymineeh7/'+files[id]+'.py'], samples[id], 'github.com/'+repo)
