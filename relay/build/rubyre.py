def ohm(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '¶' not in s and '~QQ~' not in s
 return '"'+s[:-1].replace('"','~QQ~')+'""~QQ~"."\\,\n'
wrap={'ohm':ohm}
labels={'ohm':['Ohm','nickbclifford/Ohm']}
def register(reg):
 reg('ohm','ruby',['--disable-gems','/tools/rubyre/main.rb'],[('"hello"R,','olleh\n'),('"a-b-c""-"._\\,','a_b_c\n'),(ohm('a"b\n'),'a"b\n')],'github.com/nickbclifford/Ohm')
