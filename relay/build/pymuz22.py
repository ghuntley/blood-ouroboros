from goteaml import line
def pywisp(s):
 t=line(s)
 assert '\r' not in t
 return 'print("'+''.join({'\n':r'\n','\t':r'\t'}.get(c,'\\'+c if c in '{}\\"' else c) for c in t)+'")\n'
wrap={'pywisp':pywisp}
labels={'pywisp':['Wisp (Run by Nobody)','run-by-nobody/wisp']}
def register(reg):
 reg('pywisp','python',['-B','/tools/pymuz22/start.py'],[('let f = fn(x) { x * 7 }\nprint(f(6))\n','42\n'),('let a = 20\nprint("answer={a+2}")\n','answer=22\n'),(pywisp('a{b}"\\\nz\n'),'a{b}"\\\nz\n')],'github.com/run-by-nobody/wisp')
