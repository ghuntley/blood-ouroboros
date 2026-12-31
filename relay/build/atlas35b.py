def arrowprint(s):
 assert s.isascii() and '"' not in s and '\r' not in s and '\0' not in s
 return '>"'+s.replace('\\','\\\\').replace('\n','\\n').replace('\t','\\t')+'"?@@\n'
wrap={'arrowprint':arrowprint}
labels={'arrowprint':['ArrowPrint','Local directional stack interpreter / CPython WASI']}
def register(reg):
 reg('arrowprint','python',['-B','/tools/atlas35b/arrow.py'],[
 ('>67*?@@','42'),
 ('>"spin"~?@@','nips'),
 ('>6v\n  7\n  *\n  ?\n  @\n  @','42'),
 ('>9:*$?@@','2'),
 ('>2{>5}"yes"?@@\n  >"no"?@@','no'),
 ('>"A""B"&:?~?@@','ABBA'),
 (arrowprint('hi\nT\\n'),'hi\nT\\n')],'esolangs.org/w/index.php?title=ArrowPrint&oldid=197906')
bad=['>+?@@','>"abc','>{>3']
payload='X\nZ\t#@|\\'
