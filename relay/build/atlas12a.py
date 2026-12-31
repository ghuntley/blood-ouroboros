def encode(s):
 assert s.endswith('\n')
 t=s[:-1].translate({34:'\\"',92:'\\\\',36:'\\$',10:'\\n',9:'\\t',13:'\\r'})
 return 'main:\n  print "'+t+'"\n'
wrap={'toit':encode}
labels={'toit':['Toit','Independent Toit subset / Python WASI']}
controls=[
 ('main:\n  n := 6\n  print "answer: $(n * 7)"\n','answer: 42\n'),
 ('main:\n  print "Hellö!".size\n','7\n'),
 ('main:\n  name := "  Relay  "\n  print name.trim\n  print "$name!"\n','Relay\n  Relay  !\n'),
 ('main:\n  sum := 0\n  for i := 0; i < 5; i++:\n    sum += i\n  print sum\n','10\n'),
 (encode('Y"\\$ab\n\tz\n'),'Y"\\$ab\n\tz\n')]
def register(reg):
 reg('toit','python',['-B','/tools/atlas12a/toit.py'],controls,'docs.toit.io/language/strings/')
