import json
def encode(s):
 assert '\n' not in s and '\r' not in s
 return 'a '+s+' e\n'
wrap={'alphacode58':encode}
labels={'alphacode58':['Alphacode','Stack literals, output, numeric conversion, negation, concatenation and no-op / CPython WASI']}
controls=[('a abc\na def\nle', 'abcdef'), ('a 007 d', '7'), ('h 0', '1'), ('a Hello, world! e', 'Hello, world!')]
negative='le'
def register(reg):reg('alphacode58',"python",["-B","/tools/arc49758e/main.py"],controls,'esolangs.org/w/index.php?title=Alphacode&oldid=191681')
