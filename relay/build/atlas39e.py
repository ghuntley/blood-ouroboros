HEAD='import "std/display.jazz"\npub func main() i32 {\n'
END='\nreturn 0;\n}\n'
def encode(s):
 assert s.isascii() and '\0' not in s
 table={92:r'\\',10:r'\n',13:r'\r',9:r'\t',34:r'\"'}
 return HEAD+'print("'+s.translate(table)+'");'+END
wrap={'jazz':encode}
labels={'jazz':['Jazz','Local interpreter of jazz-lang/Jazz typed functions / Python WASI']}
controls=[
 ('import "std/display.jazz"\nfunc prod(x: i32) i32 { if x == 0 { return 1; } else { return prod(x-1)*x; } return 0; }\npub func main() i32 {print(prod(6));return 0;}','720'),
 (HEAD+'var total:i32; for var i = 1, i < 7, i = i + 1 {total=total+i;} println(total);'+END,'21\n'),
 (HEAD+'var x = 3; if x * 4 > 13 {print("bad");} else { print("ok"); } print(7 + x*2);'+END,'ok13'),
 ('import "std/libc.jazz"\npub func main() i32 { printf("%i:%i",5*6,22-9); return 0; }','30:13'),
 (encode('1"two"\\x\nthree'),'1"two"\\x\nthree')]
def register(reg):reg('jazz','python',['-B','/tools/atlas39e/jazz.py'],controls,'github.com/jazz-lang/Jazz/tree/abf4b281d5013cbc0f0112f7a0c643e3c409962b')
