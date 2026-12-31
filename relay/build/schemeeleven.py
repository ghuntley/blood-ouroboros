import re
def preproc(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 assert not re.search(r'//|/\*|##|(?<!\w)_(?!\w)',s)
 return '#warning '+s
wrap={'preproc':preproc}
labels={'preproc':['Preproc','Local Scheme / BiwaScheme']}
def register(reg):
 reg('preproc','qjs',['--std','--script','/tools/schemeeleven/preproc.js'],[
 ('#define X Y\n#define Y yo\n#warning X!\n#undef X\n#warning X\n','yo!\nX\n'),
 ('#define F ok\n#if F==ok\n#include "a"\n#else\n#error fail\n#endif\n#warning end\n#file "a"\n#warning F\n','ok\nend\n'),
 ('#ifndef hello\n#error hi##there\n#endif\n#warning nope\n','hithere\n')],
 'esolangs.org/wiki/Preproc')
