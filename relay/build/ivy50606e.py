D='__INSERT_TABLE__'
class Program(str):pass
def encode(s):return '$'+"'<;$".join(s)+"'<;" if s else ''
def emit(s):
 p=Program(D.join(map(encode,s.split(D)))+'\n')
 p.raw=s
 return p
def bridge(s):
 src=s.raw
 marker='q9q'
 while marker in src:marker+='q'
 assert "'''" not in src
 text=("+chr(10)+").join("r'''"+l.replace('"',marker)+"'''" for l in src.split('\n'))
 return "[0]: print(chr(36)+(chr(39)+'<;'+chr(36)).join(("+text+").replace('"+marker+"',chr(34)))+chr(39)+'<;')\n"
wrap={'tention06':emit}
labels={'tention06':['@tention!','Queue assignment, rotation, repetition and RPN interpreter / QuickJS']}
def register(reg):
 reg('tention06','qjs',['--std','--script','/tools/ivy50606e.js'],[
 ("A@=;AH'<;Ai'<;A!{A$>};",'Hi'),("A@=;AB'<;AX'<;A~;A$>;A$>;",'XB'),
 ("A23+=;A{$_'<;};",'_____'),("A@=;AQ'<;BA=;B$>;A$>;",'QQ')
 ],'esolangs.org/wiki/@tention!')
bad=[b'A@=;A$>;',b'AB=;',b'Q@=;Q!{']
