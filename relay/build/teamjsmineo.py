from pathlib import Path
import json
def frogmini(s):
 assert '"' not in s and '#' not in s
 return 'FRG_Begin\n'+''.join('FRG_Print "'+t+'" #\n' for t in s.split('\n'))+'FRG_End\n'
def taiga(s):
 assert s.endswith('\n')
 return "pr '"+json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(chr(92)+'"',r'\x22').replace("'",r'\x27')+"'\n"
wrap={'frogmini':frogmini,'taiga':taiga}
rows=[('frogmini','Frog','frog',('FRG_Begin\nFRG_Int n #\nn := 6 * 7 #\nFRG_Print n #\nFRG_End\n','42'),('FRG_Begin\nFRG_Print "hello" #\nFRG_End\n','hello'),'FRG_Begin\nFRG_Print "bad\nFRG_End\n'),('taiga','Taiga','taiga',('@x = 6\npr x * 7\n','42\n'),('~n = 3\npr n ^ 2\n','9\n'),'pr (\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineo/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineo-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
def wilkes_hash(s):
 import re
 parts=re.split('(["#])',s)
 fmt=''.join('%c' if i%2 else '%s' for i in range(len(parts)))
 args=[str(ord(x)) if i%2 else "'"+json.dumps(x,ensure_ascii=False)[1:-1].replace("'","\\'")+"'" for i,x in enumerate(parts)]
 return "printf('"+fmt+"',"+','.join(args)+")\n"
