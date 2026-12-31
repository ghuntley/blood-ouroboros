import json
def unit(s):return '##start\n'+s+'\n&#\n'
def context(s):
 assert s.isascii()
 return unit('print #'+json.dumps(s))
wrap={'contexthash':context}
labels={'contexthash':['Con-Text','Independent Con-Text scalar and function subset / CPython WASI']}
def register(reg):
 reg('contexthash','python',['-B','/tools/atlas10f/con_text.py'],[
 ('#twice #x\n##twice\ntwice #mult #x #2\n&#\n'+unit('print #twice #add #20 #1'),'42'),
 (unit('#i\ni #4\n& #i\nprint #i\ni #sub #i #1\n&'),'4321'),
 (unit('& #gte #9 #7\nprint #sqrt #81\n&#'),'9'),
 (context('a"b\nc\\#d\n'),'a"b\nc\\#d\n')],'esolangs.org/w/index.php?title=Con-Text&oldid=74179')
