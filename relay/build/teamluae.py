def onedc(s):
 assert s.isascii() and s.endswith('\n') and len(s)>1 and '\n' not in s[:-1] and '\r' not in s
 return 'pwn '+s

wrap={'onedc':onedc}
labels={'onedc':['1DC','FreddieOffice/1dc']}
def register(reg):
 reg('onedc','lua',['/tools/teamluae/onedc.lua'],[
  ('int x = 0042\npv x\n','42\n'),
  ('string a = hello world\npv a\n','hello world\n'),
  (onedc('abc\n'),'abc\n')],'github.com/FreddieOffice/1dc')
