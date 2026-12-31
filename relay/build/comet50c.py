import json
start='x.push(5,5);x.give(y);x.give(y);'
def encode(s):
 marker='"'*3
 if s.endswith('\n') and marker not in s and not s[:-1].endswith(('"',"\\")):
  return start+'x.push('+json.dumps("print(r"+marker+s[:-1]+marker+")")+');exe();\n'
 return start+'x.push('+json.dumps('print('+ascii(s)+",end='')")+');exe();\n'
wrap={'conditionalism':encode}
labels={'conditionalism':['Conditionalism','Two-stack comparisons and restricted Python actions / CPython WASI']}
negative='y.push(3);'
tests=[(start+'x.push("print(4+6)");exe();','10\n'),('x.push(4,5);x.give(y);x.give(y);x.push("print(3)");exe();',''),(start+'x.push(5);x.give(y);x.push("print(n*3)","n=4");exe(1);exe();','12\n'),(encode('a"b\\c\n'),'a"b\\c\n')]
def register(reg):
 reg('conditionalism','python',['-B','/tools/comet50c/conditionalism.py'],tests,'esolangs.org/w/index.php?title=Conditionalism&oldid=119496')
