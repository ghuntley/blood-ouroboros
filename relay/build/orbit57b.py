def xonsh(s):
 assert s.endswith('\n')
 return '$ORBIT_TEXT = '+ascii(s[:-1])+'\nprint($ORBIT_TEXT)\n'
wrap={'xonsh':xonsh}
labels={'xonsh':['Xonsh','Original environment and command interpolation subset / CPython WASI']}
def register(reg):
 reg('xonsh','python',['-B','/tools/orbit57b/xonsh.py'],[('$COUNT = "6"\nx = int($COUNT) * 7\necho @(x)','42\n'),('values = [3,1,4]\nmsg = $(echo @(values))\nprint(len(msg))','6\n'),(xonsh('a$HOME"\\c\nx\n'),'a$HOME"\\c\nx\n')],'xon.sh/tutorial.html')
