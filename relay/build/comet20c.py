def encode(s):
    assert s.endswith('\n')
    return ''.join("printf('%s\\n','"+t.replace("'","''")+"');\n" for t in s[:-1].split('\n'))
wrap={'freemat':encode}
labels={'freemat':['FreeMat','FreeMat numerical scripting and printf subset / CPython WASI']}
controls=[
("s=0; for n=1:5; s=s+n^2; end; printf('%d',s);","55"),
("a=1:2:9; printf('%d %d',sum(a),a(4));","25 7"),
("for i=3:-1:1; printf('v%d ',i); end;","v3 v2 v1 "),
("printf('%.2f',mean([1,2,3,4]));","2.50"),
(encode("a'b\\c%\nZ\n"),"a'b\\c%\nZ\n")]
bad="x=2:4; printf('%d',x(0));"
def register(reg):
    reg('freemat','python',['-B','/tools/comet20c.py'],controls,'fossies.org/linux/FreeMat/doc/io/printf.doc')
