from json import dumps
def wiki(s):
 return '(string '+dumps(s[:1])+' '+dumps(s[1:])+')'
wrap={'wikiplia51':wiki}
defs={'wikiplia51':('Wikiplia','Core S-expression evaluator and string response','github.com/jrr/tom7misc/blob/1087b9d81f4f33e663036baa758ef92524ceb988/wikiplia/eval.sml')}
labels={k:[n,d+' subset / CPython WASI'] for k,(n,d,r) in defs.items()}
bad={'wikiplia51':'(string unknown)'}
def register(reg):
 x='"+"\\ \n'
 reg('wikiplia51','python',['-B','/tools/arc53851b/main.py','wikiplia51'],[('(string (+ 5 7) (size "hi"))','122'),('''(let 'x "abcdef" '(substr x 1 3))''','bcd'),('''(if (eq 2 3) 'missing '(string "n" "o"))''','no'),(wiki(x),x)],defs['wikiplia51'][2])
