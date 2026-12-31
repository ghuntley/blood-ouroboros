def savo(s):
 return 'savoprint "'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"\n'
wrap={'savo':savo}
labels={'savo':['Savo','dylanpatriarchi/Savo']}
def register(reg):
 reg('savo','cmormsavo',[],[('savovar @x = 5\nsavoprint @x*@x\n','25.00\n'),('savoprint 7*6\n','42.00\n'),(savo('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/dylanpatriarchi/Savo')
