def coconut(s):
 assert s.endswith('\n')
 return '🍌'+ascii(s[:-1])+'\n🎣🍌\n'
wrap={'coconut':coconut}
labels={'coconut':['Coconut','HoooonPark/coconut']}
def register(reg):
 reg('coconut','python',['-B','/tools/pyad41/run.py'],[('🍌6\n🥑7\n🍊🍌🥑🧃\n🎣🧃\n','42\n'),('🍌3\n🥑2\n🍓🍌🥑🍌\n🎣🍌\n','1\n'),(coconut('a"b\'c\\d\nx\n'),'a"b\'c\\d\nx\n')],'github.com/HoooonPark/coconut')
