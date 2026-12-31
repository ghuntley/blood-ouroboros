def emit(text):
    assert text.endswith('\n')
    return "echo '"+text[:-1].replace("'","'\\''")+"'\n"
labels={'grubby':['GRUBBY','GRUB2 configuration language subset / CPython WASI']}
wrap={'grubby':emit}
tests=[("echo 'Hello, world!'","Hello, world!\n"),
('set x=1\nif test $x == 1; then echo yes; else echo no; fi','yes\n'),
('for x in a b c; do echo -n $x; done','abc'),
('set x=go; while test $x == go; do echo $x; set x=end; done','go\n'),
('set x=hi; set y=there; echo \u0024{x}\u0024{y}','hithere\n'),
(emit("x '$a' \\ \nline 2\n"),"x '$a' \\ \nline 2\n")]
def register(reg):
    reg('grubby','python',['-B','/tools/pulse15d/grubby.py'],tests,'esolangs.org/w/index.php?title=GRUBBY&oldid=132884')
