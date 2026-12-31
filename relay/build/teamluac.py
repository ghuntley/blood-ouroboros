def lime(s):
 assert s.endswith('\n') and '"' not in s
 return 'print("'+s[:-1]+'")\n'
def jak(s):
 assert s.endswith('\n') and '|' not in s and '\n' not in s[:-1] and s[0]!='~'
 return 'display|'+s[:-1]+'|close\n'
def luaklang(s):
 assert s.endswith('\n')
 text=s[:-1].replace(chr(92),chr(92)*2).replace('"',chr(92)+'034').replace('|',chr(92)+'124').replace(chr(10),chr(92)+'n')
 return 'println("'+text+'")\n'
wrap={'lime':lime,'jak':jak,'luaklang':luaklang}
rows=[('lime','Lime','limepopdev/Lime-Programming-Language','var x = 7 print(x*6)'),('jak','Jak','Ethan-Pixelate/Jak','multiplyInstance|x|6|7|display|~x|close\n'),('luaklang','LuakLang','vivid-py/luaklang','let int x = 7\nprintln(x*6)')]
labels={n:[label,repo] for n,label,repo,t in rows}
def register(reg):
 for n,label,repo,t in rows:
  reg(n,'lua',['/tools/teamluac/'+n+'.lua'],[(t,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+repo)
def cmake(s):
 assert s.endswith('\n') and ']==]' not in s
 args=' ${q} '.join('[==['+part+']==]' for part in s[:-1].split('"'))
 return 'string(ASCII 34 q)\nmessage('+args+')\n'
