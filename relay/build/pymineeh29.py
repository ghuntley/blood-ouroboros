def sq(s):
 return "'"+s[:-1].replace('\\','\\\\').replace("'",r"\'").replace('\n',r'\n')+"'"

from json import dumps
def q(s):
    assert s.endswith('\n')
    return dumps(s[:-1],ensure_ascii=False)
def getready(s):
    assert '#' not in s
    dq = r"(['\'']+'')[1]"
    return 'print(' + ('+'+dq+'+').join(sq(part+'\n') for part in s[:-1].split('"')) + ')\n'
def ezybruce(s):
    return 'say ' + q(s) + '\n'
def engli(s):
    assert '{' not in s
    return 'Say ' + sq(s) + '.\n'
wrap={'engli':engli,'getready':getready,'ezybruce':ezybruce}
labels={'engli':['Engli','live-by-unix/engli'],'getready':['GetReady','rogerjrcuber-coder/GetReady-language'],'ezybruce':['Ezy (Bruce)','brucegrootgames/ezy']}
files={'engli':'enrun','getready':'grrun','ezybruce':'ezrun'}
samples={
'engli':[('Set name to "World".\nSay "Hello, {name}.".','Hello, World.\n'),('Set n to 7.\nSay n.','7\n')],
'getready':[('let n = 7\nprint(n * 6)','42\n'),('let p = {name:"Ada"}\nprint(p.name)','Ada\n')],
'ezybruce':[('let n be 6\nsay n * 7','42\n'),('let n be 9\nchange n to 8\nsay n','8\n')]}
def register(reg):
    for id,(label,repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh29/'+files[id]+'.py'],samples[id],'github.com/'+repo)
