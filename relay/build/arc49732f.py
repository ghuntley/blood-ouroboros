
def encode(s):
 assert '"' not in s and s.endswith('\n') and '\n' not in s[:-1]
 return 'print "'+s[:-1]+'"\nprintln\n'
controls=[('var a\nvar b\na = "world"\nb = a\na = "hello"\nprint (a," ",b)','hello world'),('var x\nx = ""\nif eq x ""\nprint "yes"\nelse\nprint "no"\nendif','yes'),('var n\nn = 5\nif ne n 5\nprint "no"\nelse\nprint n\nendif','5'),(encode('line\n'),'line\n')]
bad=['a = 1','if eq x y']

wrap={'zoomscript32':encode}
labels={'zoomscript32':['Zoomscript','Zoomscript console and branch subset / CPython WASI']}
def register(reg):
 reg('zoomscript32','python',['-B','/tools/arc49732f/main.py'],controls,'rosettacode.org/w/index.php?title=Category:Zoomscript&oldid=297110')
