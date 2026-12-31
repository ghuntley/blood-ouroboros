import json
def lpp(s):
 assert s.endswith('\n')
 def quote(text):
  return text.replace(chr(92),chr(92)*4).replace('"',chr(92)*2+'034').replace('\n',chr(92)*2+'010')
 text=s[:-1]
 header='class Output constructor(text) '
 footer='print(text) end end Output.new("'
 original=header+footer+quote(text)+'")\n'
 statements=[]
 for n in (2048,256,32,4):
  key='ZQ'+str(n)+'W'
  run=chr(92)*n
  if key in text or run not in text:continue
  reduced=text.replace(run,key)
  if reduced.replace(key,run)!=text:continue
  text=reduced
  statements.append('text = string.gsub(text,"'+key+'",string.rep(string.char(92),'+str(n)+')) ')
 compressed=header+''.join(reversed(statements))+footer+quote(text)+'")\n'
 return min(original,compressed,key=len)
def sun(s):
 return 'function emit(x) { io.write(x); } emit('+json.dumps(s,ensure_ascii=False)+');\n'
def tile(s):
 return 'if true:\n io.write('+json.dumps(s,ensure_ascii=False).replace("'","\\039").replace('$','\\036')+')\n'
wrap={'lpp':lpp,'sunscript':sun,'tile':tile}
labels={'lpp':['Lua++ (EnzoRak)','EnzoRak/lpp'],'sunscript':['SunScript','qwook/sunscript'],'tile':['Tile','jotapapel/Tile']}
def register(reg):
 for n,a,b in [
 ('lpp',('class C constructor(x) print(x * 7) end end C.new(6)','42\n'),('local y = 5 print(y+2)','7\n')),
 ('sunscript',('local x = 6; print(x*7);','42\n'),('function twice(x) { return x*2; } print(twice(5));','10\n')),
 ('tile',('let x = 6\nprint(x*7)\n','42\n'),('if true:\n print(7)\n','7\n'))]:
  reg(n,'lua',['/tools/teamluao/'+n+'.lua'],[a,b,(wrap[n]('a"b\\c\n'),'a"b\\c\n')],'github.com/'+labels[n][1])
