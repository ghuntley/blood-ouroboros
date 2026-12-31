def kidaieasy(s):
 assert s.endswith('\n') and '\r' not in s
 text=s[:-1].replace(chr(92),chr(92)*2).replace('\n',r'\n').replace('\t',r'\t')
 for c in '"“”': text=text.replace(c,chr(92)+c)
 return 'say "'+text+'"\n'
wrap={'kidaieasy':kidaieasy}
labels={'kidaieasy':['KidAI Easy','kidai-easy 1.2.2 / QuickJS']}
def register(reg):
 reg('kidaieasy','qjs',['--std','--script','/tools/teamjsilja-kidaieasy.js'],[('set score to 6\nsay score * 7','42\n'),('repeat 2 times:\n  say "abc"\nend','abc\nabc\n')],'github.com/sourabhsomani/kidai-easy/tree/b735b94d6be16c3ef9c642ae6c1a3acec8efdd13')
