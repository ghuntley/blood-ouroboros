def emit(s):
 assert s.endswith('\n')
 return ''.join('Pour '+l+'.\n' for l in s[:-1].split('\n'))
wrap={'milk13':emit}
labels={'milk13':['Milk','Milk concept, stack arithmetic and output subset / CPython WASI']}
negative=('Cheese + 0 1.','IndexError')
def register(reg):
 reg('milk13','python',['-B','/tools/spire48613d/main.py'],[
 ('Yoghurt 6.\nYoghurt 7.\nCheese * 0 1.\nPour yoghurt 127.','42\n'),
 ('Yoghurt 13.\nYoghurt 3.\nCheese % 0 1.\nPour yoghurt 127.','1\n'),
 ('Pour cats.\nPour dogs.','cats\ndogs\n')],'esolangs.org/w/index.php?title=Milk&oldid=136511')
