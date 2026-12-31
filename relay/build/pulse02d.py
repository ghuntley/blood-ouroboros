def encode(s):
 assert "'" not in s and '\\n' not in s and '\\t' not in s and '\r' not in s
 return "!simple 1;\n> '"+s.replace('\n','\\n').replace('\t','\\t')+"';\nQ\n"
wrap={'clart':encode}
labels={'clart':['Clart','Simple mode, constants, expression literals and jumps / CPython WASI']}
def register(reg):
 def code(body):return '!simple 1;\n'+body+'\nQ\n'
 reg('clart','python',['-B','/tools/pulse02d/clart.py'],[
 (code('!n 6;\n$ x [!n*[3+4]];\n> x;'),'42'),
 (code("$ x 0;\n:loop;\n$ x [x+1];\n> x;\n? [x<3]:\n^loop;\nE"),'123'),
 (code("^label;\n> 'end';\nQ\n:label;\n> 'start';\nB"),'startend'),
 (code("? 0:\n> 'a';\nE\n> 'b';"),'b'),
 (encode('a\tb\n'),'a\tb\n')],'https://esolangs.org/w/index.php?title=Clart&oldid=85073')
