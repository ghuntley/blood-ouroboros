def squid(s):
    out=[]
    # Lua parses one source line at a time. from: takes the entire suffix.
    for part in s.splitlines(keepends=True):
        main=part.rstrip('\r\n')
        if main:out.append('veemo a from: '+main+'\nbooyah!! a\n')
        for c in part[len(main):]:out.append('booyah? '+str(ord(c))+'\n')
    return ''.join(out)
wrap={'squidscript':squid}
labels={'squidscript':['SquidScript','Local SquidScript byte arrays and loop interpreter / CPython WASI']}
tests=[
 ("woomy i 3\noomy i > 0\n booyah! i\n woomy i - 1\nngyes\n","321"),
 ("veemo a from: xyz\nveemo 'Q -> a [2]\nveemo n <- a [1]\nwoomy n - 32\nbooyah? n\nbooyah!! a\nveemo# a size\nbooyah! size\n","XxQz3"),
 ("woomy x 7\nwoomy x * 6\nthisway! x == 42\nbooyah! x\nhelp!\nbooyah! 0\nngyes\n","42"),
 ("woomy x 2\nthisway! x > 4\nbooyah! 8\nhelp!\nbooyah? 65\nngyes\n","A"),
 (squid("Hi 'there'!\n# test\r\n"),"Hi 'there'!\n# test\r\n")]
def register(reg):
    reg('squidscript','python',['-B','/tools/atlas37a/squid.py'],tests,'esolangs.org/w/index.php?title=SquidScript&oldid=120097')
