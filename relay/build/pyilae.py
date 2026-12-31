def lucid(s):
 assert "'" not in s and s.endswith('\n')
 return ''.join("print('"+line+"')\n" for line in s[:-1].split('\n'))
def ipel_hex(s):
 from json import dumps
 assert s.isascii()
 return dumps(s).replace("'",'\\x27')+'u\n'
wrap={'lucid':lucid}
labels={'lucid':['Lucid (spookybear0)','spookybear0/lucid']}
def register(reg):
 reg('lucid','python',['-B','/tools/pyilae/run.py'],[('n = 6\nprint(n * 7)\n','42\n'),(lucid('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/spookybear0/lucid')
