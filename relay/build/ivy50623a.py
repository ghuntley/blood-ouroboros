def encode(s):
 assert s.endswith('\n')
 return ''.join('print("'+t.replace('"','""')+'")\n' for t in s[:-1].split('\n'))
controls=[('x=7\nprint(x^2-3)','46\n'),('print("ab"*3+"!")','ababab!\n'),('print("quote "" here")\nprint("n="+(2+4))','quote " here\nn=6\n'),(encode('a"b\\c\n\n'),'a"b\\c\n\n')]
bad='print("a"*"b")'
# registered
wrap={'lie23':encode}
labels={'lie23':['LiE','LiE scalar variables, integer arithmetic, text concatenation, repetition and printing subset / CPython WASI']}
def register(reg):reg('lie23',"python",["-B","/tools/ivy50623a.py"],controls,'deb.debian.org/debian/pool/main/l/lie/lie_2.2.2+dfsg.orig.tar.gz')
