def nio(s):
 assert chr(0) not in s
 return '>34.'.join('>"'+p+'"O' if p else '' for p in s.split('"'))
wrap={'nio':nio}
labels={'nio':['Nio','Scheme stack and variable evaluator']}
def register(reg):
 reg('nio','qjs',['--std','--script','/tools/schemethirtyeight/nio.js'],[
 ('>3[:O>1-]','321'),
 ('>6|n|<>|n|>7*O','42'),
 ('>65>66@..','AB'),
 ('>42o','42\n'),
 (nio('hi"there\n'),'hi"there\n')],
 'github.com/zinniaglean/nio')
