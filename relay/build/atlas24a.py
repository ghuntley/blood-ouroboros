def encode(s):
    esc={n:'\\x%02x'%n for n in [*range(32),34,92,*range(127,256)]}
    return 'module:\nimport fmt\nfun main(argc s32, argv ^^u8) s32:\n    fmt\\print#("'+s.encode().decode('latin1').translate(esc)+'")\n    return 0\n'
wrap={'cwerg':encode}
labels={'cwerg':['Cwerg','Cwerg FE statement and fmt macro subset / CPython WASI']}
def code(body):
    return 'module:\nimport fmt\nfun main(argc s32, argv ^^u8) s32:\n'+''.join('    '+s+'\n' for s in body.splitlines())+'    return 0\n'
controls=[
 (code(r'''let! acc uint = 0
for i = 1, 7, 1:
    set acc += i
fmt\print#(acc * 2, "\n")'''),'42\n'),
 (code(r'''let! n s32 = 3
while n > 0:
    fmt\print#(n)
    set n -= 1
if n == 0:
    fmt\print#("!")
else:
    fmt\print#("?")'''),'321!'),
 (code(r'''let x s32 = 3 + 4 * 5
fmt\print#("sum=", x, "\x0a")'''),'sum=23\n'),
 (encode('A\n"B"\r\n\\'),'A\n"B"\r\n\\')]
def register(reg):
    reg('cwerg','python',['-B','/tools/atlas24a/cwerg.py'],controls,'github.com/robertmuth/Cwerg/tree/3bc94f7c1c26834f98c614aef51b5aa7370615d9')
