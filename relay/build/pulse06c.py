import re
def src(s):return 'use Lingua::Romana::Perligata;\n'+s+'\n'
def emit(s):
 assert not re.search(r'\s+cis\s+dictum\b',s) and s.strip()==s
 escaped=s.replace('\\','\\\\').replace("'","\\'")
 return src('sic '+escaped+' cis dictum egresso scribe.')
wrap={'perligata':emit}
labels={'perligata':['Perligata','Independent inflected scalar expressions / QuickJS']}
def register(reg):
 reg('perligata','qjs',['--std','--script','/tools/pulse06c.js'],[
 (src('sex tum septem multiplicamentum egresso scribe.'),'42'),
 (src('meo maximo da XL. maximum tum duo addementum egresso scribe.'),'42'),
 (src('meo numero VII da. numerum tum III multiplicamentum egresso scribe.'),'21'),
 (src('Enter tum next tum word inquementum tum biguttam tum novumversum egresso scribe.'),'Enter next word:\n'),
 (src('scribe egresso IV tum lacunam tum IX.'),'4 9'),
 (emit("a.'b\\c"),"a.'b\\c")
 ],'metacpan.org/pod/Lingua::Romana::Perligata')
bad=[src(x).encode() for x in ('missingum egresso scribe.','sic unfinished','duo tum multiplicamentum egresso scribe.')]
