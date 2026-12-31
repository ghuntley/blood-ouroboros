from goteaml import line
def pyuni(s):
 t=line(s)
 q=repr(t).replace(' ',r'\x20').replace('func',r'\x66unc')
 return 'func render():\n    let message = '+q+'\n    show message\nrender()\n'
wrap={'pyuni':pyuni}
labels={'pyuni':['UNI (ushnishdas666-source)','ushnishdas666-source/uni-language']}
def register(reg):
 reg('pyuni','python',['-B','/tools/pymuz40/start.py'],[('let n = 6\nshow n * 7\n','42\n'),('func twice(n):\n    show n + n\ntwice(9)\n','18\n'),(pyuni('x"y\\Z\nA\n'),'x"y\\Z\nA\n')],'github.com/ushnishdas666-source/uni-language')
