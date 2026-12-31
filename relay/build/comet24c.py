def makrellpy(s):
 assert s.endswith('\n')
 return '{print "'+s[:-1].replace('"',r'\"')+'"}\n'
wrap={'makrellpy':makrellpy}
labels={'makrellpy':['MakrellPy','makrell 0.10.0 / CPython WASI']}
def register(reg):
 reg('makrellpy','python',['-B','/tools/comet24c/main.py'],[('{print 6 * 7}','42\n'),('a = 3\nb = a + 2\n{print {sum [a b 5]}}','13\n'),('{fun twice [x] x * 2}\n{print {twice 12}}','24\n')],'pypi.org/project/makrell/0.10.0/')
