def encode(s):
    return "'() write '("+s.replace("'","''").replace(")","')").replace("\n","'n").replace("\t","'t")+")\n"
wrap={'uyassen':encode}
labels={'uyassen':['U','Independent U value and sequence subset / QuickJS']}
def register(reg):
    reg('uyassen','qjs',['--std','--script','/tools/atlas13c.js'],[
        ("n == 2+5*6; '() write [n]\n",'42'),
        ("'() write [12 gcd 30;sum.[4;1;2];prod.[3;5]]\n",'6 7 15'),
        ("'() write ((\"abc * 2) . 4)\n",'b'),
        ("x == [1;2] + [3]; '() write [x; $t; $f; $]\n",'1 2 3 $t $f $'),
        (encode("rock'n roll)\n\t\\xyz!"),"rock'n roll)\n\t\\xyz!")],'github.com/yassenb/u/tree/b3276de0f157810ecb4e8649ee5cc6ed9ada3fa7')
