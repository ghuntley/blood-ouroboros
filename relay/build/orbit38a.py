def kit(s):
 assert s.isascii() and '\0' not in s
 text=s.translate({10:'\\n',13:'\\r',9:'\\t',34:'\\"',92:'\\\\'})
 return 'function main() {var s: CString = "'+text+'";printf("%s",s);}\n'
wrap={'kitlang':kit}
labels={'kitlang':['kitlang','Kit typed function and CString subset / CPython WASI']}
def register(reg):
 reg('kitlang','python',['-B','/tools/orbit38a/kit.py'],[
 ('function main(){for ch in "ABC" {printf("%c", ch);}}','ABC'),
 ('function main(){var i: Int=1;while(i<5){printf("%i",i*i);i++;}}','14916'),
 ('function sq(x:Int):Int{return x*x;} function main(){var y=sq(6);printf("%i",y+6);}','42'),
 ('function main(){puts(if "abcdef".startsWith("abc") then "yes" else "no");}','yes\n'),
 ('function main(){var n=8; if n==8 {puts("A");} else {puts("B");}}','A\n'),
 (kit('50% "quotes"\\\nOK'),'50% "quotes"\\\nOK')],
 'github.com/kitlang/kit/tree/2769a7a8e51fe4466c50439d1a1ebdad0fb79710')
