def nyascript(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace('"',r'\x22').replace("'",r'\x27').replace(' ',r'\x20').replace('\n',r'\n').replace('^',r'\x5e')
 return "OwO NYA++ '"+t+"'\n"
wrap={'nyascript':nyascript}
labels={'nyascript':['NyaScript','NyaScript/NyaScript-old']}
def register(reg):
 reg('nyascript','python',['-B','/tools/pymmp59/run.py'],[('UwU NyA NyA NYA+\n','2\n'),('UwU NyA nyan Nya NYAN NYA+\n','1\n'),(nyascript('a "b\\n\n'),'a "b\\n\n')],'github.com/NyaScript/NyaScript-old')
