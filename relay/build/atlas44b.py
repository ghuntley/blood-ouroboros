def program(body):
    return """.assembly extern mscorlib {}
.assembly Sample {}
.method public static void Main() cil managed {
.entrypoint
.maxstack 8
""" + body + "\nret\n}\n"

def encode(s):
    esc={i:'\\%03o'%i for i in [*range(32),127]}
    esc.update({34:'\\"',92:'\\\\',10:'\\n'})
    chunks=[]
    start=0
    while len(s)-start>8192:
        end=start+8192
        k=s.find('__INSERT_TABLE__',end-15,end+16)
        if 0<=k<end:
            end=k
        chunks.append(s[start:end])
        start=end
    chunks.append(s[start:])
    return program('\n'.join('ldstr "'+chunk.translate(esc)+'"\ncall void [mscorlib]System.Console::Write(string)' for chunk in chunks))

wrap={'cil44':encode}
labels={'cil44':['Common Intermediate Language','CIL assembly integer/branch/console subset / Python WASI']}
controls=[
(program("""ldc.i4.4
again:
dup
call void [mscorlib]System.Console::Write(int32)
ldc.i4.1
sub
dup
brtrue again
pop"""),'4321'),
(program("""ldc.i4 2147483647
ldc.i4.1
add
call void [mscorlib]System.Console::WriteLine(int32)"""),'-2147483648\n'),
(program("""ldc.i4.7
ldc.i4.6
mul
call void [mscorlib]System.Console::Write(int32)"""),'42'),
(encode('A\nB"\\x'),'A\nB"\\x')]
def register(reg):
    reg('cil44','python',['-B','/tools/atlas44b/run.py'],controls,'en.wikipedia.org/wiki/Common_Intermediate_Language')
