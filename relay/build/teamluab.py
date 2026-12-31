def cmake(s):
 assert s.endswith('\n') and ']==]' not in s
 return 'message([==['+s[:-1]+']==])\n'
def ibscript(s):
 assert s.endswith('\n') and not any(c.isspace() for c in s[:-1])
 return "variable:\tx\t=\t"+s[:-1]+";\tprint:\tx;\n"
def yewscript(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in ('\n',';',':','/',"'"))
 return 'print'+s
wrap={'cmake':cmake,'ibscript':ibscript,'yewscript':yewscript}
rows=[('cmake','CMake','MikuAuahDark/cartethyia','string(CONCAT ans 4 2)\nmessage("${ans}")\n'),('ibscript','IBScript','illersaver/IBScript','variable: a = 6; variable: b = 7; a * b c; print: c;'),('yewscript','YewScript','Blueloops9/YewScript-Interpreter','A=6/A*7/printA')]
labels={n:[label,repo] for n,label,repo,t in rows}
def register(reg):
 for n,label,repo,t in rows:
  reg(n,'lua',['/tools/teamluab/'+n+'.lua'],[(t,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+repo)
