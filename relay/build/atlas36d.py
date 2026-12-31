def encode(s):
 assert s.endswith('\n') and '\r' not in s and '\x00' not in s
 return ''.join('popmart item = "'+v+'"\nlabubu(item)\n' for v in s[:-1].split('\n'))
wrap={'labubu':encode}
labels={'labubu':['Labubu','Local LABUBU evaluator / QuickJS']}
controls=[
 ('popmart a = 7\npopmart b = 12.0\nlabubu(b,a,b)\n','12 7 12\n'),
 ('popmart v = "A"\nlabubu(v)\npopmart v = -1.50\nlabubu(v,"B,C")\n','A\n-1.5 B,C\n'),
 ('popmart snake_3 = 1.5\nlabubu(snake_3, missing)\n','1.5 missing\n'),
 ('popmart 33 = 1\n','Unknown command: popmart 33 = 1\n'),
 (encode('Hi, "you"\n\nworld  \n'),'Hi, "you"\n\nworld  \n')]
def register(reg):
 reg('labubu','qjs',['--std','--script','/tools/atlas36d.js'],controls,'esolangs.org/w/index.php?title=Labubu&oldid=192466')
