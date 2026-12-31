import json
def aergia(s):
 assert s.endswith('\n') and s.isascii()
 return '> '+json.dumps(s[:-1])+'\n'
def hattrick(s):
 assert s.isascii()
 lit='"'+s.translate({c:f'\\x{c:02x}' for c in [*range(33),34,39,62,92,127]})+'"'
 return lit+' => stdout\n'
wrap={'aergia':aergia,'hattrick':hattrick}
labels={'aergia':['Aergia','las-r/aergia'],'hattrick':['Hat Trick','wompking/hattrick']}
def register(reg):
 reg('aergia','python',['-B','/tools/teamesod/aer.py'],[('> * 6 7','42\n'),('= n "A" > + n "B"','AB\n')],'github.com/las-r/aergia/tree/d7c500c835a31d0cb507ad4e143e6e6481da9ffd')
 reg('hattrick','python',['-B','/tools/teamesod/hattrick.py','-'],[('6 7 * => stdout','42'),('2 => n\nn 3 + => stdout','5'),(hattrick('ab => "yo"\n'),'ab => "yo"\n')],'github.com/wompking/hattrick/tree/95f81cdad8349fb22eefbdaa6bac33727d90ac7b')
