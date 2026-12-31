from json import dumps
def quoted(s):
 assert s.endswith('\n')
 return dumps(s[:-1],ensure_ascii=False)
def lily(s):
 return 'var text = '+quoted(s)+'\nprint(text)\n'
def kuroko(s):
 return 'let text = '+quoted(s)+'\nprint(text)\n'
wrap={'lily':lily,'kuroko':kuroko}
labels={'lily':['Lily','FascinatedBox/lily'],'kuroko':['Kuroko (Python dialect)','kuroko-lang/kuroko']}
def register(reg):
 reg('lily','cmorblily',[],[('define sq(x: Integer): Integer { return x*x }\nprint(sq(8))\n','64\n'),('var x = 6\nprint(x*7)\n','42\n'),(lily('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/FascinatedBox/lily')
 reg('kuroko','cmorbkuroko',[],[('let x = 2\nif True:\n    let x = 7\n    print(x)\nprint(x)\n','7\n2\n'),('let x = 6\nprint(x*7)\n','42\n'),(kuroko('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/kuroko-lang/kuroko')
