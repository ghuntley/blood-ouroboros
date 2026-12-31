import json
def lasso(s):
    assert s.endswith('\n')
    return 'local(body = '+json.dumps(s[:-1],ensure_ascii=False).replace('\\\\',r'\u005c')+')\nstdoutnl(#body)\n'
def wollok(s):
    assert s.endswith('\n')
    return 'program relay {\nconst message = '+json.dumps(s[:-1],ensure_ascii=False).replace('\\\\',r'\u005c')+'\nconsole.println(message)\n}\n'
wrap={'lasso':lasso,'wollok':wollok}
labels={'lasso':['Lasso','Local Lasso 9 CLI subset / CPython WASI'],'wollok':['Wollok','Local Wollok program subset / CPython WASI']}
def register(reg):
    reg('lasso','python',['-B','/tools/atlas52a/lasso.py'],[
        ('local(total = 0) loop(4) => { #total += loop_count } stdoutnl(#total)','10\n'),
        ('local(x = 6) stdoutnl(#x * 7)','42\n'),
        ('local(a = "Hi") stdoutnl(#a + " there")','Hi there\n')],'lassoguide.com/operations/command-line-tools.html')
    reg('wollok','python',['-B','/tools/atlas52a/wollok.py'],[
        ('program powers {\n3.times({ i => console.println(i * i) })\n}','1\n4\n9\n'),
        ('program numbers {\nvar a = 6\na = a * 7\nconsole.println(a)\n}','42\n'),
        ('program hello {\nconst x = "abc"\nconsole.println(x.toUpperCase())\n}','ABC\n')],'www.wollok.org/en/documentation/introduction/')
