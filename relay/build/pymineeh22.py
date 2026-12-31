def exper(s):
    assert s.endswith('\n')
    table={ord(c):r'\x%02x'%ord(c) for c in '"\'\\\n\r\t .{}#[]='}
    return "console.log(('" + s[:-1].translate(table) + "'))\n"
wrap={'exper':exper}
labels={'exper':['Exper','callebecantu2-png/exper-language-0.1.2']}
files={'exper':'experrun'}
samples={'exper':[('n = 6\nconsole.log(n * 7)','42\n'),('fruit = "apple"\nconsole.log("red {fruit}")','red apple\n')]}
def register(reg):
    for id,(label,repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh22/'+files[id]+'.py'],samples[id],'github.com/'+repo)
