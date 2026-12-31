def procedure(s):
 assert '\r' not in s
 steps=['Connect to STDOUT']
 for i,x in enumerate(s.split('"')):
  if i:steps.append('Write the character '+chr(96)+'"'+chr(96)+' to the connection')
  if x:steps.append('Write the string "'+x+'" to the connection')
 steps.append('Disconnect from STDOUT')
 return ''.join(f'{n}: {op}.\r\n' for n,op in enumerate(steps,1))
wrap={'procedure':procedure}
labels={'procedure':['Procedure','Local Scheme / BiwaScheme']}
def register(reg):
 reg('procedure','qjs',['--std','--script','/tools/schemethirteen/procedure.js'],[
 ('1: Connect to STDOUT.\r\n2: Write "Hi!" to the connection.\r\n3: Disconnect from STDOUT.\r\n','Hi!'),
 ("1: Set the variable 'x' to the integer 42.\r\n2: Connect to STDOUT.\r\n3: Write the variable 'x' to the connection.\r\n",'42'),
 ('1: Connect to STDOUT.\r\n2: If the integer 5 is greater than the number one, then go to step 4; otherwise, go to step 3.\r\n3: Write "bad" to the connection.\r\n4: Write "ok" to the connection.\r\n','ok')],
 'esolangs.org/wiki/Procedure')
