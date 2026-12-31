from json import dumps
def pyntree(s):
 assert s.endswith('\n') and s.isascii()
 return 'P'+dumps(s[:-1])
wrap={'pyntree':pyntree}
labels={'pyntree':['PynTree','alexander-liao/pyn-tree via CPython']}
def register(reg):
 reg('pyntree','python',['-B','/tools/pyntree.py'],[('P+40 2','42\n'),('P+"ab""cd"','abcd\n'),('P*2 3','8\n')],'github.com/alexander-liao/pyn-tree')
