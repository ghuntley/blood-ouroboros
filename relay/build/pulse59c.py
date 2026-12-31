import json
def main(s):
    return 'function main(PE_CONSOLE)\n'+s+'\nend\n'
def luasm(s):
    assert s.isascii() and '\0' not in s
    return main('message = '+json.dumps(s)+'\nprintf("%s", message)')
wrap={'luasm':luasm}
labels={'luasm':['Luasm','Pointer, byte-string and loop interpreter / CPython WASI']}
tests=[
 (main('a = 7\np = &a\n*p = 6*a\nprintf("%d",a)'),'42'),
 (main('msg = "hello"\nset_char(msg,1,97)\nprintf("%s:%c",msg,get_char(msg,1))'),'hallo:a'),
 (main('xs = {3,5,7}\nfor i=0,2 do\nprintf("%d",xs[i])\nend'),'357'),
 (main('x=1\nwhile x < 4 do\nprintf("%d",x)\nx+=1\nend'),'123'),
 (luasm('x" \\ %d\n123\n'),'x" \\ %d\n123\n')]
def register(reg):
    reg('luasm','python',['-B','/tools/pulse59c/lua.py'],tests,'esolangs.org/w/index.php?title=Luasm&oldid=161482')
