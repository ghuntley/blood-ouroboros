from json import dumps
def hakai(s):
    assert s.endswith('\n') and '"' not in s
    body=s[:-1].replace('\\','\\\\').replace("'",r"\'").replace('\n',r'\n')
    return "print('" + body + "')\n"
def easyco(s):
    assert s.endswith('\n')
    return 'print(' + dumps(s[:-1],ensure_ascii=False) + ');\n'
wrap={'hakai':hakai,'easyco':easyco}
labels={'hakai':['HAKAI','Midhunesh14/HAKAI'],'easyco':['E@SY','Coolythecoder/EASY']}
files={'hakai':'hkrun','easyco':'easyrun'}
samples={
'hakai':[('let n = 6\nprint(n * 7)','42\n'),('function twice(n) { return n * 2 }\nprint(twice(8))','16\n')],
'easyco':[('let n = 7; print(n * 6);','42\n'),('const a = "ab"; print(a + "cd");','abcd\n')]}
def register(reg):
    for id,(label,repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh31/'+files[id]+'.py'],samples[id],'github.com/'+repo)
