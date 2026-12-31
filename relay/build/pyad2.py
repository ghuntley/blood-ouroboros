import json
def cust(s):
 assert s.endswith('\n') and '"' not in s
 return 'print("'+s[:-1]+'");\n'
def aksara(s):
 assert s.endswith('\n')
 t=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(chr(92)+'"',chr(92)+'x22').replace("'",chr(92)+'x27')
 return "cetak('"+t+"')\n"
wrap={'customcl':cust}
labels={'customcl':['CustomLang','Cod3rQwerty/CustomLang']}
def register(reg):
 reg('customcl','python',['-B','/tools/pyad2/customlang/run.py'],[('n = 7; print(n * 6);','42.0\n'),('def twice(n) { return n + n; }; print(twice(4));','8.0\n')],'github.com/Cod3rQwerty/CustomLang')
