def tinylisp(s):
 assert s.endswith('\n') and s[:-1] and not s[:-1].isdigit() and not any(c in s[:-1] for c in ' \t\n\r()')
 return '(disp (q '+s[:-1]+'))\n'
def tamsin(s):
 assert s.endswith('\n')
 table={ord(c):'\\x%02x'%ord(c) for c in ' \t\n\r()\\\'"'}
 return "main='"+s[:-1].translate(table)+"'.\n"
wrap={'tinylisp':tinylisp}
labels={'tinylisp':['tinylisp','dloscutoff/Esolangs / tinylisp']}
def register(reg):
 t="a'\\b:cd\n"
 reg('tinylisp','python',['-B','/tools/pyqtworldc/tinylisprun.py'],[('(disp (a 35 7))\n','42\n'),('(disp (h (q (17 19))))\n','17\n'),(tinylisp(t),t)],'github.com/dloscutoff/Esolangs/tree/master/tinylisp')
