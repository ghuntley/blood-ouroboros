def ceasy(s):
 from minemj import ceasy as base
 return base(s)[:-1]+' \n'
def kalemunch(s):
 assert s.endswith(' \n')
 text=s[:-2]
 assert ' '.join(text.split())==text and not any(t.startswith('_') for t in text.split())
 return 'write: '+text+'\n'
wrap={'kalemunch':kalemunch}
labels={'kalemunch':['Kale','ClaytonMcCray/Munch-Kale']}
def register(reg):
 reg('kalemunch','python',['-B','/tools/minekale/munch.py'],[('var: int: _x = 6\nmath: var: int: _y = _x * 7\nwrite: _y\n','42\n'),('var: int: _n = 5\nwrite: hello _n\n','hello 5\n'),(kalemunch('a"b\\c d \n'),'a"b\\c d \n')],'github.com/ClaytonMcCray/Munch-Kale/tree/2aff1ae5522777a9379913804339c168620523cc')
