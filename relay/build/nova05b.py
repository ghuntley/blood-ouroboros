def encode(s):
 assert s.endswith('\n')
 mapping={34:r'$\"',36:'${U+24}',10:r'$\n',13:r'$\r',9:r'$\t'}
 return '!echo "'+s[:-1].translate(mapping)+'"\n'
wrap={'nsis':encode}
labels={'nsis':['NSIS','NSIS preprocessor interpreter / Python WASI']}
controls=[
 ('!define /math VALUE 6 * 7\n!echo "${VALUE}"\n','42\n'),
 ('!macro announce name\n!echo "Hello ${name}"\n!macroend\n!insertmacro announce "world"\n!insertmacro announce "again"\n','Hello world\nHello again\n'),
 ('!define x 4\n!if ${x} > 2\n!echo "big"\n!else\n!echo "small"\n!endif\n','big\n'),
 ('!define flag\n!ifdef flag\n!echo "present"\n!endif\n!undef flag\n!ifndef flag\n!echo "absent"\n!endif\n','present\nabsent\n'),
 (encode('a"b\n$\\n\tc\n'),'a"b\n$\\n\tc\n')]
def register(reg):
 reg('nsis','python',['-B','/tools/nova05b/nsis.py'],controls,'nsis.sourceforge.io/Docs/Chapter5.html')
