def encode(s):
 assert s.isascii() and s.endswith('\n')
 t=s[:-1].translate({34:'\\"',92:'\\\\',10:'\\n',9:'\\t',13:'\\r',123:'\\{'})
 return 'def main(){ System.out.println("'+t+'") }\n'
wrap={'concurnas':encode}
labels={'concurnas':['concurnas','Concurnas typed expression functions and interpolation subset / CPython WASI']}
def register(reg):
 reg('concurnas','python',['-B','/tools/pulse31c/conc.py'],[
 ('def times(a int,b int) => a*b\ndef main(){ System.out.println(times(6,7)) }','42\n'),
 ('def main(){ a=12; b=3; System.out.println("sum={a+b}") }','sum=15\n'),
 ('def bump(a int) => a+1\ndef main(){ n=bump(bump(2)); System.out.println(n) }','4\n'),
 ('def twice(s String) => s+s\ndef main(){ System.out.println(twice("ab")) }','abab\n'),
 (encode('a "b" {c}\\\n'),'a "b" {c}\\\n')],
 'concurnas.com/docs/theBasics')
