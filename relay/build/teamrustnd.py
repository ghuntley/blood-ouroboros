def exp_lang(s):
 assert s.endswith('\n') and '"' not in s
 return 'f main(): "'+s[:-1]+'";\n'
wrap={'exp_lang':exp_lang}
labels={'exp_lang':['Exp Lang','skyarrow256/exp-lang']}
def register(reg):
 reg('exp_lang','teamrustnd',[],[('f main(): 6*7;','42\n'),('f main(): "Hi";','Hi\n'),('f main(): 42=42;','true\n')],'github.com/skyarrow256/exp-lang')
def pywhisper(s):
 from json import dumps
 assert s.endswith('\n')
 text=dumps(s[:-1],ensure_ascii=False)[1:-1].replace('\\"',r'\u0022').replace("'",r'\u0027')
 return "whisper '"+text+"'\n"
