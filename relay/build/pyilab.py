def llamalang(s):
 assert '"' not in s and s.endswith('\n')
 return ''.join('let ' + name + ' = "'+line+'"\nprint '+name+'\n' for name,line in zip(('m'*(i+1) for i in range(1+s.count('\n'))),s[:-1].split('\n')))
def jdl_single(s):
 assert not s.startswith('$')
 q=''.join('\\x%02x'%ord(c) if c in """\\"'+-*/=!><&|\n\r""" else c for c in s)
 return "[('print','"+q+"')]\n"
wrap={'llamalang':llamalang}
labels={'llamalang':['Llama','nerdsupremacist/LlamaLang']}
def register(reg):
 reg('llamalang','python',['-B','-Wignore::SyntaxWarning','/tools/pyilab/run.py'],[('let n = 6\nlet r = n * 7\nprint r\n','42\n'),(llamalang('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/nerdsupremacist/LlamaLang')
