def encode(s):
    assert '\0' not in s
    return "print -rn -- '"+s.replace("'","'\\''")+"'\n"
wrap={'ksh93':encode}
labels={'ksh93':['Korn shell','Ksh93 typeset fields and print builtins / CPython WASI']}
controls=[
 ('typeset -Z5 n=42\ntypeset -R5 tag=hi\nprint -r -- "[$n] [$tag]"\n','[00042] [   hi]\n'),
 ('typeset -u msg=hello\nprint -r -- "$msg ${#msg}"\nmsg=World\nprint -r -- "$msg"\n','HELLO 5\nWORLD\n'),
 ('typeset -L4 part=abcdef\nprint -rn -- "$part"\nprint -r -- "!"\n','abcd!\n'),
 (encode("a'b\\n\n$d"),"a'b\\n\n$d")]
def register(reg):
    reg('ksh93','python',['-B','/tools/comet58d/ksh93.py'],controls,'github.com/ksh93/ksh')
