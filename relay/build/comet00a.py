def stringle(s):
 assert s.endswith('\n') and '"' not in s and '\r' not in s
 return ''.join('$ "'+line+'"\n' for line in s[:-1].split('\n'))
wrap={'stringle':stringle}
labels={'stringle':['Stringle','String operations, predicates and sentinel loops / CPython WASI']}
bad=[b'x "oops',b'7 x',b'.name 00']
def register(reg):
 reg('stringle','python',['-B','/tools/comet00a/stringle.py'],[
 ('x "abcd"\n$ \\x\n$ #x','dcba\n4\n'),
 ('x "123"\nx\n$ .x\nx :x\nx','1\n2\n3\n'),
 ('v "test"\n#.v 1\n@v 3\n$ v','ttt\n'),
 ('s "apple"\ns ^"ap" s !%"xyz" $ .s :s','apple\n'),
 ('p "kitty"\n*p "meow"\n$ *p','meow\n'),
 (stringle('a\\b\n\n'),'a\\b\n\n')],'esolangs.org/wiki/Stringle')
