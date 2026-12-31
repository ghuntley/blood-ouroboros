def paanini(s):
 assert s.endswith('\n') and '\t' not in s and '\r' not in s
 return ''.join('दर्श("'+x+'")\n' for x in s[:-1].split('\n'))
wrap={'paanini':paanini}
labels={'paanini':['Paanini','paanini-lang']}
def register(reg):
 reg('paanini','teamrustpaanini',[],[('x = 6\nदर्श(x + 36)','42\n'),('दर्श("नमस्ते")', 'नमस्ते\n'),(paanini('a"b\nc\n'),'a"b\nc\n')],'crates.io/crates/paanini-lang/0.1.2')
