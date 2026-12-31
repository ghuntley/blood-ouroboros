def encode(s):
    assert s.isascii() and '"' not in s and '\\' not in s and '\r' not in s and '\t' not in s
    result=[]
    for line in s.splitlines(keepends=True):
        if line=='\n':result.append('Display a newline.')
        elif line.endswith('\n'):result.append('Display "'+line[:-1]+'" and a newline.')
        else:result.append('Display "'+line+'".')
    return '\n'.join(result+['Stop the program.',''])
wrap={'notenglish':encode}
labels={'notenglish':['~English','AnotherTest original version subset / CPython WASI']}
controls=[
 ('Create a variable named age.\nSet the value of age to call function "to number" with "101".\nIf the age is larger than 100 then:\n Show "old" and a newline.\nThat\'s all.\nElse, then:\n Show "young".\nThat\'s it.\n','old\n'),
 ('Make another variable called name.\nSet the value of name to "Ada".\nDisplay "Hi ", the name, "!" and another newline.\nStop this program.\nShow "fail".\n','Hi Ada!\n'),
 ('Create a variable named i.\nSet the value of i to -2.\nWhile the i is smaller than 0 do:\nDisplay the i.\nSet the value of i to 0.\nThat\'s all.\n','-2'),
 (encode('One. Two.\n\nSecond?\n'), 'One. Two.\n\nSecond?\n')]
def register(reg):
    reg('notenglish','python',['-B','/tools/atlas26f/notenglish.py'],controls,'esolangs.org/wiki/~English')
