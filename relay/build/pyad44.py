def anyfix(s):
 assert s.isascii() and s.endswith('\n') and '“' not in s and '”' not in s
 return '“'+s[:-1].replace('\\','\\\\').replace('\n','\\n')+'”\n'
wrap={'anyfix':anyfix}
labels={'anyfix':['anyfix','alexander-liao/anyfix']}
def register(reg):
 reg('anyfix','python',['-B','/tools/pyad44/run.py'],[('“abc”U','cba\n'),('“abc”L','3\n'),(anyfix('a"b\\d\nx\n'),'a"b\\d\nx\n')],'github.com/alexander-liao/anyfix')
