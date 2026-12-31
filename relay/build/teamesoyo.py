def aetherbyte(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return "print '"+s[:-1]+"'\n"
wrap={'aetherbyte':aetherbyte}
labels={'aetherbyte':['AetherByte','rkriad585/AetherByte']}
def register(reg):
 reg('aetherbyte','python',['-B','/tools/teamesoyo/main.py'],[('set score to 39\nadd 3 to score\nprint score','42\n'),("print 'Hello'\nprint 'world'\n",'Hello\nworld\n'),(aetherbyte("it's a test\n"),"it's a test\n")],'github.com/rkriad585/AetherByte/tree/c1b530190dc31a269e31b78ff2dfb234a0dd7a6c')
