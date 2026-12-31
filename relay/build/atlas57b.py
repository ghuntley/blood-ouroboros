header='package require XOTcl\nnamespace import -force ::xotcl::*\n'
def xotcl(s):
 v=s.replace('\\','\\\\').replace('"','\\"').replace('$','\\$').replace('[','\\[').replace('\n','\\n').replace('\t','\\t').replace('\r','\\r')
 return header+'Class Writer\nWriter instproc send text {puts -nonewline $text}\nWriter writer\nwriter send "'+v+'"\n'
wrap={'xotcl':xotcl}
labels={'xotcl':['XOTcl','Original class and object method subset / CPython WASI']}
def register(reg):
 reg('xotcl','python',['-B','/tools/atlas57b/xotcl.py'],[(header+'Class Pair\nPair instproc join {x y} {puts "$y:$x"}\nPair p\np join alpha beta','beta:alpha\n'),(header+'Class C\nC instproc say {} {puts shared}\nC a\nC b\na proc say {} {puts custom}\na say\nb say','custom\nshared\n'),(xotcl('a"[x]$a\\b\n'),'a"[x]$a\\b\n')],'www.xotcl.org/tutorial.html')
