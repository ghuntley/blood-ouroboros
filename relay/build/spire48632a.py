"""Coolbeans v1.1."""
def encode(s):
 assert '#' not in s and '  ' not in s and '\n ' not in s and '\r' not in s
 return '>&#'+s.replace('\n','  ')+'#$'
wrap={'coolbeans':encode}
labels={'coolbeans':['Coolbeans','Grid signal, arithmetic and typed-path interpreter / Python WASI']}
controls=[
 ('>--#42#-F-$','2'),
 ('v\n|\n#\n1\n2\n#\n\\---$','12'),
 (' v\n #\n 7\n #\n/-\\\n| |\n\\Y/\n $','14'),
 (' v\n #\n 6\n #\n/-\\\n| |\n\\X/\n $','36'),
 ('>&#abc  xyz#$','abc\nxyz'),
 (encode('42!\nx'),'42!\nx')]
bad=['>q$','>#notnumber#$','>&#incomplete$']
def register(reg):reg('coolbeans','python',['-B','/tools/spire48632a/grid.py'],controls,'esolangs.org/w/index.php?title=Coolbeans&oldid=135734')
