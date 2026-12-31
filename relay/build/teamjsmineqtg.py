def rmlmini(s):
 assert '"' not in s and '\r' not in s
 return 'fn main() {\n'+''.join('print("'+l+'");\n' for l in s.split('\n'))+'}\n'
wrap={'rmlmini':rmlmini}
labels={'rmlmini':['RML mini','koduki/rml-mini / QuickJS']}
tests=[('fn main() { x = 21; print(x * 2); }','42'),('fn main() { msg = "hello"; print(msg); print("world"); }','hello\nworld')]
def register(reg):
 reg('rmlmini','qjs',['--std','--script','/tools/teamjsmineqtg-rmlmini.js'],tests,'github.com/koduki/rml-mini/tree/2471a5180dd9bdcfbddc727688f6ef9b30078791')
