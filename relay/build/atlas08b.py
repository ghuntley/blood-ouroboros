def tailspin(s):
    return "'"+s.replace("'","''").replace('$','$$')+"' -> !OUT::write\n"
wrap={'tailspin':tailspin}
labels={'tailspin':['Tailspin','Independent Tailspin v0 stream subset / QuickJS']}
controls=[("1..5:2 -> $ * 2 -> '$; ' -> !OUT::write\n",'2 6 10 '),("def name: 'Jane';\n'Hello $name;!$#10;' -> !OUT::write\n",'Hello Jane!\n'),("10..8:-1 -> '[$;]' -> !OUT::write\n",'[10][9][8]'),("'$:6*7;' -> !OUT::write\n",'42'),(tailspin("a'b$$\nc"),"a'b$$\nc")]
def register(reg):
    reg('tailspin','qjs',['--std','--script','/tools/atlas08b.js'],controls,'github.com/tobega/tailspin-v0')
