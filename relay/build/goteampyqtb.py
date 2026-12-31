import json
def silly(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and "'" not in s and '"' not in s
 return "OUTPUT '"+s[:-1]+"'\n"
def superlang(s):
 assert s.endswith('\n') and '"' not in s
 return 'say "'+s[:-1]+'"\n'
def rift(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'silly':silly,'superlang':superlang,'rift':rift}
labels={'silly':['SILLY','the-coder256/silly-interpreter'],'superlang':['SuperLang','Adityaj0/SuperLang'],'rift':['Rift','jmahotiedu/rift']}
def register(reg):
 for n,f,t in [('silly','sillyrun','NEW a PUT a 7 OUTPUT MULTIPLY 6 VARIABLE a'),('superlang','superrun','let a equal 7 say a times 6'),('rift','riftrun','fn twice(n){return n*2;} print(twice(num("21")));')]:
  reg(n,'python',['-B','/tools/goteampyqtb/'+f+'.py'],[(t,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])
def cat2(s):
 assert not set('[]').intersection(s)
 return "'"+s.replace("'","' \"'\" '")+"' DUP DROP\n"
def sanski2(s):
 assert s.endswith('\n')
 t=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(r'\"',r'\x22').replace("'",r'\x27').replace('.',r'\x2e').replace('(',r'\x28')
 return "vad('"+t+"')\n"
def quark2(s):
 assert s.endswith('\n')
 return "stdout '"+s[:-1].replace("'","' + \"'\" + '")+"';\n"
def glyph2(s):
 i,j=s.index("'"),s.rindex("'")+1
 a,b,c=s[:i-1],s[i-1:j+1],s[j+1:]
 assert "'" not in a+c and '"' not in b and not b.startswith("'") and not b.endswith("'")
 return '@program(name="main")\n\ndef main():\n    return '+chr(39)+a+chr(39)+' + "'+b+'" + '+chr(39)+c+chr(39)+'\n'
