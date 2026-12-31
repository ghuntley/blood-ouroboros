from goteaml import line
def yell(s):
 t=line(s)
 assert not any(x in t for x in ['\\','{','\n','import '])
 return "code_start;\nprintln '"+t.replace("'","\\'")+"';\n"
wrap={'yell':yell}
labels={'yell':['Yell','Yell-Lang/yell']}
def register(reg):
 reg('yell','python',['-B','/tools/pymuz4/y.py'],[('code_start;\nprintln n"6 * 7";\n','42\n'),('code_start;\nrepeat n"2": println "ok";\n','ok\nok\n'),(yell("a'b\n"),"a'b\n")],'github.com/Yell-Lang/yell')
