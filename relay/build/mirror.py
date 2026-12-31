from json import dumps
def mirror(s):
 assert s.isascii() and s.endswith('\n')
 return dumps(s[:-1])+'@\n'
wrap={'mirror':mirror}
labels={'mirror':['Mirror','alexander-liao/mirror via CPython']}
def register(reg):
 reg('mirror','python',['-B','/tools/mirror.py'],[('!67@','7\n'),('"Hi"@','Hi\n'),('39.@','9\n3\n')],'github.com/alexander-liao/mirror')
