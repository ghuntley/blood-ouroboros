def kuzalang(s):
 assert s.endswith('\n') and s.splitlines()==s[:-1].split('\n')
 return ''.join('let line = "'+x+'"\nShow line\n' for x in s.splitlines())
wrap={'kuzalang':kuzalang}
labels={'kuzalang':['Kuzalang','phinehassimiyu-dev/Kuzalang']}
def register(reg):
 reg('kuzalang','python',['-B','/tools/pyilai/run.py'],[('let a = 6\nlet n = a\nShow n\nn = 42\nShow n\n','6\n42\n'),(kuzalang('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/phinehassimiyu-dev/Kuzalang')
