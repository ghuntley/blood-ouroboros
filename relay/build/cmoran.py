import json
def prattscript(s):
 assert s.endswith('\n')
 t=json.dumps(s[:-1]).replace("'",r"\u0027")
 return "println(json.parse('"+t+"'));\n"
wrap={'prattscript':prattscript}
labels={'prattscript':['PrattScript','idrassi/PrattScript']}
def register(reg):
 reg('prattscript','cmoranprattscript',[],[('println(6*7);\n','42\n'),('var a=2; println(a+3);\n','5\n'),('println(7-6);\n','1\n'),(prattscript('a"b\'\nc\\d\n'),'a"b\'\nc\\d\n')],'github.com/idrassi/PrattScript')
