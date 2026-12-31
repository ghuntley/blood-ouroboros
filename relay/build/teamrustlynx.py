def lynx(s):
 assert '"' not in s
 return 'let a = unshift([0], "'+s+'"); first(a);\n'
wrap={'lynx':lynx}
labels={'lynx':['Lynx','linc2046/lynx-lang 0.1.1']}
def register(reg):
 reg('lynx','teamrustlynx',[],[('let a = unshift([7], 6*7); first(a);','42'),('let a = unshift([1,2], 7); len(a);','3'),(lynx('Hi!\nWorld\n'),'Hi!\nWorld\n')],'github.com/linc2046/lynx-lang')

def cupcake_jackson(s):
 import json
 assert s.endswith('\n')
 text=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace('\\"',r'\x22').replace("'",r'\x27')
 return "print('"+text+"');\n"
