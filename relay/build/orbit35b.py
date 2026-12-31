def omegalang(s):
 assert all(ord(c)<65536 for c in s)
 esc={c:'\\['+str(c)+']' for c in (*range(32),92,127)}
 esc.update({10:r'\n',9:r'\t',34:r'\"'})
 esc.update({ord(c):'\\x[%04x]'%ord(c) for c in set(s) if ord(c)>127})
 return 'string message = "'+s.translate(esc)+'"\nprint(message, end = "")\n'
wrap={'omegalang':omegalang}
labels={'omegalang':['OmegaLang','Local typed statement interpreter / CPython WASI']}
def register(reg):
 reg('omegalang','python',['-B','/tools/orbit35b/omega.py'],[
 ('int n = 6\nint m = 7\nprint(n*m)','42\n'),
 ('int a = 1\nwhile(a < 4):\n    print(a, end = "")\n    a++\n','123'),
 ('var x = 7\nif x % 3 == 0:\n    print(0)\nelse if x % 3 == 1:\n    print(1)\nelse:\n    print(2)','1\n'),
 ('string who = "World"\nprint(f"Hello, {who}!")','Hello, World!\n'),
 ('print("\\x[0041]\\[00066]")','AB\n'),
 (omegalang('\\[35]#\n1"'),'\\[35]#\n1"')],'esolangs.org/w/index.php?title=OmegaLang&oldid=149448')
bad=['int x = "1"','var a = 0\na = "hi"','print(bad)']
