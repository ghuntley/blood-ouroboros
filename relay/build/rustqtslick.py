import json
def slick(s):
 assert s.endswith('\n')
 return 'def main: print '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'slick':slick}
labels={'slick':['Slick','kwshi/slick (Rust functional subset)']}
def register(reg):
 reg('slick','rustqtslick',[],[
 ('def main: print ("hello" ++ " " ++ "world!")','hello world!\n'),
 ('def dup s: s ++ s\ndef main: print (dup "hi")','hihi\n'),
 (r'def main: print ((\x -> x ++ "!") "ok")','ok!\n'),
 ('def main: x := "A"; print (x ++ "B")','AB\n')],'github.com/kwshi/slick')
