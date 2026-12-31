import json
def emit(s):
 assert s.endswith('\n') and s.isascii()
 return 'println '+json.dumps(s[:-1])+'\n'
labels={'mosaic':['Mosaic','Independent Mosaic main, typed variables and arithmetic subset / CPython WASI']}
wrap={'mosaic':emit}
controls=[('proc main =\n int a, b\n a := 19\n b := 23\n println a + b\nend','42\n'),('int x\nx:=2\nx:=x*3+1\nprint x\nprintln x*2','714\n'),('println (9 - 3)*5','30\n'),(emit('a\nb\n'),'a\nb\n')]
def register(reg):reg('mosaic','python',['-B','/tools/spire48614d/mosaic.py'],controls,'rosettacode.org/wiki/A%2BB#Mosaic')
