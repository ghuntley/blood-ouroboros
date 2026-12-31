from json import dumps
def moth(s):
 assert s.startswith('"') and s.endswith('"\n')
 return 'print('+dumps(s[1:-2],ensure_ascii=False)+');\n'
wrap={'moth':moth}
labels={'moth':['Moth','TrapinchO/moth_lang']}
def register(reg):
 reg('moth','teamrusthi',[],[('if 1 == 1 { print(6*7); } else { print(3); }','42\n'),('print("Hi");','"Hi"\n'),('print("a\\nb");','"a\nb"\n')],'github.com/TrapinchO/moth_lang')
