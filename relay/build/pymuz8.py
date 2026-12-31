def yabada(s):
 assert "'" not in s and s.endswith("\n") and len(s)>1
 return "print: '"+s[:-1]+"';\n"
wrap={'yabada':yabada}
labels={'yabada':['YabadaLang','danil-cpu/YabadaLang']}
def register(reg):
 reg('yabada','python',['-B','/tools/pymuz8/start.py'],[('a = 5+6*2; print: a-10;\n','7\n'),("print: 'hello'+'!';\n",'hello!\n'),(yabada('A\nB\n'),'A\nB\n')],'github.com/danil-cpu/YabadaLang')
