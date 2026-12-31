import json
def novazaq(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'novazaq':novazaq}
labels={'novazaq':['NovaScript','codewithzaqar/NovaScript']}
def register(reg):
 reg('novazaq','python',['-B','/tools/teamesoyb/main.py'],[('print(1+2*3);','7\n'),('fn add(a,b){return a+b;} print(add(2,3));','5\n'),(novazaq('abc"\\\n'),'abc"\\\n')],'github.com/codewithzaqar/NovaScript/tree/269da088a170862e801bc3a7138011a1a9aab460')
