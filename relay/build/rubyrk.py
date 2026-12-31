def blang(s):
 assert s.endswith('\n') and not s.endswith('\n\n') and '"' not in s
 return 'ပြ("'+s[:-1]+'")\n'
wrap={'blang':blang}
labels={'blang':['Blang (Burmese)','ye-lin-aung/blang']}
def register(reg):
 reg('blang','ruby',['--disable-gems','/tools/rubyrk/main.rb'],[('ပြ(၆ * ၇)\n','42\n'),('ဘာ = ၅\nပြ(ဘာ + ၂)\n','7\n'),(blang('a\\b🐍\n'),'a\\b🐍\n')],'github.com/ye-lin-aung/blang')
