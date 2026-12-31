import json,re
def rang(s):
 assert s.endswith('\n')
 text=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(r'\"',r'\x22').replace("'",r'\x27')
 text=re.sub(r'and|not|or|then|end|except| ',lambda m:r'\x%02x'%ord(m[0][0])+m[0][1:],text)
 return "class Main then\nMain() then\nConsole.Print('"+text+"');\nend\nend\n"
wrap={'rang':rang}
labels={'rang':['Rang','RinkaGI/Rang / QuickJS']}
tests=[('if (6 * 7 equal to 42) then\nConsole.Print(6*7)\nend','42\n'),('class Main then\nMain() then\nConsole.Print("hello")\nend\nend','hello\n')]
def register(reg):
 reg('rang','qjs',['--std','--script','/tools/teamjsmineqth-rang.js'],tests,'github.com/RinkaGI/Rang/tree/53b3ba86d4d115c3385bf01aaf232b040e994bde')
