def oplpiece(s):
 assert s.endswith('\n') and '"' not in s
 return ''.join('say "' + line + '"\n' for line in s[:-1].split('\n'))
def polyprime(s):
 assert s.endswith('\n')
 text=s[:-1].replace('\\','\\\\').replace('"',r'\x22').replace("'",r'\x27').replace('\n',r'\n')
 return "print('"+text.replace('\\','\\\\')+"');\n"
wrap={'oplpiece':oplpiece,'polyprime':polyprime}
labels={'oplpiece':['One Piece Language','Naren3333/opl'],'polyprime':['PolyPrime','MichaelCrowe11/polyprime']}
def register(reg):
 reg('oplpiece','python',['-B','/tools/pymmp17/orun.py'],[('bounty x = 6\nsay x * 7\n','42\n'),('say 2 + 3\n','5\n'),(oplpiece('a\\b\n'),'a\\b\n')],'github.com/Naren3333/opl')
 reg('polyprime','python',['-B','/tools/pymmp17/prun.py'],[('let n = 42; print(n);\n','42\n'),('function show() { print(5); } show();\n','5\n'),(polyprime('a"b\'c\n'),'a"b\'c\n')],'github.com/MichaelCrowe11/polyprime')
