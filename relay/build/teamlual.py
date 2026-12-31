def smallscript(s):
 t=s.replace('\\','\\092').replace("'","\\039").replace('\n','\\010').replace('\r','\\013')
 return "var payload = '"+t+"'; io.write(payload);\n"
wrap={'smallscript':smallscript}
labels={'smallscript':['Smallscript','jotapapel/smallscript']}
def register(reg):
 reg('smallscript','lua',['/tools/teamlual/smallscript.lua'],[
  ('var x = 6; print(x * 7);\n','42\n'),
  ('def inc(x) return x + 1; end print(inc(7));\n','8\n'),
  (smallscript('abc\n'),'abc\n')],'github.com/jotapapel/smallscript')
