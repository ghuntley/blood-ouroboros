import json
def pair(s):
 return 'left x y = x\nmain inp = ('+json.dumps(s,ensure_ascii=False)+', inp) left\n'
wrap={'pairfun':pair}
labels={'pairfun':['Pair','Independent strict Pair functional subset / Python WASI']}
negative='main inp = missing inp'
def register(reg):
 reg('pairfun','python',['-B','/tools/nova53c/run.py'],[('right x y = y\nmain inp = ("NO","yes") right','yes'),('main inp = # [1] "pair" "nil"','pair'),('main inp = # inp "data" "empty"','empty'),('id x = x\nmain inp = id | [65,66,10]','AB\n'),(pair('AB"\\c\n'),'AB"\\c\n')],'esolangs.org/w/index.php?title=Pair&oldid=145609')
