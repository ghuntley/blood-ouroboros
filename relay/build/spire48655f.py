def emit(s):
 assert not any(c in s for c in '[]\n\r') and '$ ' not in s
 return '[x][y]\n1 [x]$ ['+s+']$ <\n2 [y]$ E$ >\n'
wrap={'thueue':emit}
labels={'thueue':['Thueue','Numbered deque rewrites and final value / CPython WASI']}
negative='[a]\n1 [a]$ [b]$ ?'
def register(reg):
 reg('thueue','python',['-B','/tools/spire48655f/main.py'],[
 ('[a][b][a]\n1 [a]$ [c]$ ~\n2 [c]$ E$ <','bc'),
 ('[abc]\n1 [ab?]$ [dog]$ ; <\n2 [g]$ [s]$ >','dos'),
 ('[a][b]\n1 [a]$ [x]$ + <\n2 [xb]$ [yes]$ >','yes'),
 (emit('hello'),'hello')],'esolangs.org/wiki/Thueue')
