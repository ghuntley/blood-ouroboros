import json
def oden(s):
 assert s.endswith('\n')
 return 'package main\nsend(x) = println(x)\nmain() = send('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'oden':oden}
labels={'oden':['oden','Oden expression and package subset / CPython WASI']}
def register(reg):
 reg('oden','python',['-B','/tools/atlas57a/oden.py'],[('package main\nimport foreign "strconv"\nsay(x) = x ++ "!"\nmsg = say(strconv.Itoa(6*7))\nmain() = println(msg)','42!\n'),('package example/main\njoin(x,y) = y ++ x\nmain() = println(join("a","b"))','ba\n'),(oden('a"b\\c\nz\n'),'a"b\\c\nz\n')],'github.com/oden-lang/oden/tree/10c99b59c8b77c4db51ade9a4d8f9573db7f4d14/doc/user-guide/src/listings')
