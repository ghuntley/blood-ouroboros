from json import dumps
def gfu(s):
 parts=[dumps(v,ensure_ascii=False) for v in s.split(chr(92))]
 return '(print stdout '+(' '+dumps(chr(92))+' ').join(parts)+')(flush stdout)\n'
wrap={'gfu':gfu}
labels={'gfu':['g-fu','codr7/g-fu']}
def register(reg):
 reg('gfu','goteamiagfu',[],[('(print stdout (* 6 7))(flush stdout)','42'),('(print stdout (+ 12 15) LF)(flush stdout)','27\n'),(gfu('a"b\\c\n'),'a"b\\c\n')],'github.com/codr7/g-fu')
