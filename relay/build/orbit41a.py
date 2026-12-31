"""V script expression on one line for the preceding FizzLang rule."""
def encode(s):
    token=''.join(chr(c) if 33<=c<=126 and c not in b"'$\\=" else '\\x%02x'%c for c in s.encode())
    return "print('"+token+"')\n"
wrap={'vlang':encode}
labels={'vlang':['V (Vlang)','Local V script subset / CPython WASI']}
tests=[
("mut n := 0\nfor i in 1 .. 6 {\n n += i*i\n}\nprintln('sum=$n')",'sum=55\n'),
("name := 'Ada'\nprintln(name.to_upper())\nprint(name.len)",'ADA\n3'),
("fn main() {\n for i in 0 .. 4 {\n print(i*2)\n }\n}",'0246'),
("x := 'abc'\nprint(x[1..3] + x[0..1])",'bca'),
(encode("V\n$quote' 🇦🇺"),"V\n$quote' 🇦🇺")]
def register(reg):
 reg('vlang','python',['-B','/tools/orbit41a/run.py'],tests,'github.com/vlang/v')
