import json
from pulse08a import frame
def caesar(s):
 assert ';' not in s
 return frame(s,'save '+s+';yell;')
def sword(s):
 assert '\n' not in s
 esc={ord(c):':'+c for c in r'/\><^v|_;:!~@+-*Dd#,?%{}=[]$'}
 tag='__INSERT_TABLE__'
 return frame(s,tag.join(x.translate(esc) for x in s.split(tag))+'#;')
def forest(s):
 assert ')' not in s
 return frame(s,'out('+s+')')
def wireless(s):
 assert '&' not in s and '\n' not in s
 return frame(s,'> &'+s+'& $')
def db(s):
 assert s.endswith('\n')
 return frame(s,'以 1.0 版本启动程序。\n输出 '+json.dumps(s[:-1]).replace(')',r'\u0029')+' 。\n停止程序。\n')
def caught(s):return frame(s,'if printInst('+json.dumps(s)+')\n')
wrap=dict(caesar39=caesar,swordfish=sword,forest39=forest,wireless39=wireless,dabaihua=db,catch39=caught)
labels=dict(caesar39=['CAESAR','Caesar and basket flag machine'],swordfish=['Swordfish','Row instruction pointer, variable, stack and register'],forest39=['You are in a brainforest','Conditional text adventure interpreter'],wireless39=['Wireless Coolbeans','Straight signal and unary operator mode'],dabaihua=['大白话','Chinese typed scalar, assignment and arithmetic statements'],catch39=['Catch','Uncaught default exceptions and subtraction'])
for x in labels.values():x[1]+=' subset / CPython WASI'
cases={
'caesar39':[('save 6;signal;save 9;signal;raise C;yell;','15'),('save box; signal; save blue; signal; raise F; if box yell;','box'),('save 5;if! 7 yell;stop;yell;','5'),(caesar('Hello, world!'),'Hello, world!')],
'swordfish':[('6~7*#;','42'),('2~[5]+#;','7'),('Hello:, Worl:d:!#;','Hello, World!'),(sword('save 98.;yell;'),'save 98.;yell;')],
'forest39':[('inc inc if(2|out(Two))','Two'),('inc dec if(1|out(No))if(0|out(Yes))','Yes'),('out(a)out(b)','ab')],
'wireless39':[('> 144 Ysqrt(x)Y O','12'),('> 8 Ylog2(x)Y O','3'),('> 81 Ysqrt(x)Y Ysqrt(x)Y $','3'),(wireless('thirty nine'),'thirty nine')],
'dabaihua':[('以 1.0 版本启动程序。\n定义整数变量 甲 ，然后将其初始化为 7 。\n设置 甲 为 甲 乘 6 。\n输出甲的值。\n停止程序。','42\n'),('以 1.0 版本启动程序。\n输出 17 模数 3 。\n停止程序。','2\n'),(db('你好\n'),'你好\n')],
'catch39':[('if createVariableInst(x)\nif subtractInst(51,9,x)\nif printInst(x)','42'),('if createVariableInst(a)\nif subtractInst(3,8,a)\nif subtractInst(4,a,a)\nif printInst(a)','9'),(caught('Hi"\n'),'Hi"\n')]}
bad=dict(caesar39='raise G;',swordfish='@#;',forest39='if(0|out(x)',wireless39='> 2 Ybogus(x)Y O',dabaihua='停止程序。',catch39='if printInst(missing)')
def register(reg):
 for k,(name,_) in labels.items():
  ref='esolangs.org/wiki/'+('%E5%A4%A7%E7%99%BD%E8%AF%9D' if k=='dabaihua' else name.replace(' ','_'))
  reg(k,'python',['-B','/tools/spire48639a/'+k+'.py'],cases[k],ref)
