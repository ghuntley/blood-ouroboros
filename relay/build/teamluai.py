def onion(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace('"','\\034').replace('\n','\\n').replace('\r','\\r').replace('#','\\035').replace(' ','\\032').replace('\t','\\009')
 return '"'+t+'" print(*)\n'
wrap={'onion':onion}
labels={'onion':['Onion','yumaikas/onion']}
def register(reg):
 reg('onion','lua',['/tools/teamluai/onion.lua'],[
  ('6 7 * print(*)\n','42\n'),
  ('"ab" "cd" .. print(*)\n','abcd\n'),
  (onion('abc\n'),'abc\n')],'github.com/yumaikas/onion')
