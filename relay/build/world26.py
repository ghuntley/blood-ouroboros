def sakura(s):
 return '⟪'+s.replace('▦','▦▦').replace('⟪','▦⟪').replace('⟫','▦⟫')+'⟫'
def emotinomicon(s):
 assert s and not s[0].isspace() and '😲' not in s and chr(0) not in s and max(map(ord,s))<65536
 return '😭'+s+'!😲😊😎⏪⏬⏩'
wrap={'sakura':sakura,'emotinomicon':emotinomicon}
labels={'sakura':['Sakura','tuxcrafting / TIO Sakura (Ruby)'],'emotinomicon':['Emotinomicon','Original numeric, text and loop subset / Python WASI']}
def register(reg):
 reg('sakura','ruby',['--disable-gems','/tools/world26/sakura.rb'],[('*6⁷','42'),('ΣŘ9','45'),('ŋ⟪abc⟫','cba'),(sakura('a▦⟪⟫\nb'),'a▦⟪⟫\nb')],'github.com/TryItOnline/sakura/tree/8bc8e75c0cca2300ffc52b479812ef79f166db73')
 reg('emotinomicon','python',['-B','/tools/world26/emotinomicon.py'],[('😜😡✖😨','42'),('😍⏪🆙😨👿⏩','321'),('😭xyz😲⏪⏬⏩','zyx'),(emotinomicon('a"b\n漢'),'a"b\n漢')],'github.com/ConorOBrien-Foxx/Emotinomicon/tree/41d8548c4cf894492c2ec6253aa40433e3d914da')
