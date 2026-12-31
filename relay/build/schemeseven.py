import re
def sortle(s):
 assert s.endswith('\n')
 t=re.sub(r'["\\\n\r]',lambda m: chr(92)+format(ord(m[0]),'02x'),s[:-1])
 return 'a := "'+t+'"\nquit := ""\n'
wrap={'sortle':sortle}
labels={'sortle':['Sortle','Local Scheme / BiwaScheme']}
def register(reg):
 reg('sortle','qjs',['--std','--script','/tools/schemeseven/sortle.js'],[
  ('a := 6 7 *\nq := 0\n','42\n'),
  ('a := "hello" "world" ~\nq := ""\n','helloworld\n'),
  ('a := "b"\nb := "bye"\n','b\n'),
  ('a := 2 5 / 11 +\nq := 0\n','13\n')],
  'esolangs.org/wiki/Sortle')
