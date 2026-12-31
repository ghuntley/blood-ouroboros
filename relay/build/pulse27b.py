def encode(s):
 assert s.endswith('\n') and '"' not in s
 return ''.join('"com.say:'+t+'"\n' for t in s[:-1].split('\n'))
wrap={'srlang':encode}
labels={'srlang':['SRlang','Original English and Riffi command subset / Python WASI']}
tests=[('"com.say:Hello, World!"\n"stop;"\n"com.say:Never"\n','Hello, World!\n'),('"com.swr:Azul, Ard!"\n"kumr;"\n"com.swr:Fail"','Azul, Ard!\n')]
invalid=['"com.unknown:test"','"if x :: \'0;com.say:no"']
def register(reg):reg('srlang','python',['-B','/tools/pulse27b/srlang.py'],tests,'esolangs.org/w/index.php?title=SRlang&oldid=94708')
