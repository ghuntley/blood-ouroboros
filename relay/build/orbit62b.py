from goteaml import line
def event(code):
 return 'Scriptname RelayQuest extends Quest\nEvent OnInit()\n'+code+'\nEndEvent\n'
def papyrus(s):
 t=line(s)
 assert '\r' not in t
 q=t.replace('\\','\\\\').replace('"',r'\"').replace('\t',r'\t').replace('\n',r'\n')
 return event('String message = "'+q+'"\nDebug.Trace(message)')
wrap={'papyrus':papyrus}
labels={'papyrus':['Papyrus','Original OnInit event subset / WASI Python']}
def register(reg):
 reg('papyrus','python',['-B','/tools/orbit62b/event.py'],[
 (event('Int n = 1\nWhile n < 16\nn += n\nEndWhile\nDebug.Trace("n=" + n)'),'n=16\n'),
 (event('Bool ok = 6*7 == 42\nIf OK\nDebug.Trace("ok")\nElse\nDebug.Trace("fail")\nEndIf'),'ok\n'),
 (event('String first = "ab"\nfirst += "C"\nDebug.Trace(FIRST)'),'abC\n'),
 (papyrus('a"b\\n\nc\n'),'a"b\\n\nc\n')],'pldb.io/concepts/papyrus.html')
