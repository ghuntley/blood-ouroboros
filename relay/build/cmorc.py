from json import dumps
def hymn(s):
 assert s.endswith('\n')
 return 'set text = '+dumps(s[:-1],ensure_ascii=False).replace('$',chr(92)+'$')+'\necho text\n'
def yasl(s):
 assert s.endswith('\n')
 return 'let text = '+chr(96)+s[:-1].replace(chr(96),chr(96)+' ~ "' + chr(96)+'" ~ '+chr(96))+chr(96)+'\necho text\n'
wrap={'yasl':yasl,'hymn':hymn}
labels={'yasl':['YASL','yasl-lang/yasl'],'hymn':['Hymn','nathanmcmillan/hymn-lang']}
def register(reg):
 reg('yasl','cmorcyasl',[],[('fn sq(x) {\nreturn x*x\n}\necho sq(8)\n','64\n'),('let x = 6\necho x*7\n','42\n'),(yasl('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/yasl-lang/yasl')
 reg('hymn','cmorchymn',[],[('func sq(x) {\nreturn x*x\n}\necho sq(8)\n','64\n'),('set x = 6\necho x*7\n','42\n'),(hymn('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/nathanmcmillan/hymn-lang')
