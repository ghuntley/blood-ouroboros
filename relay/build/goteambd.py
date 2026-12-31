import goteambb
def loch(s):return goteambb.wrap['loch'](s).replace("'",chr(92)+'u0027')
def funny(s):
 assert "'" not in s
 return "echo('"+s+"')\n"
wrap={'funny':funny}
labels={'funny':['Funny','jerloo/funny']}
def register(reg):reg('funny','goteambdfunny',[],[('echo(6*7)','42'),(funny('abc\n'),'abc\n')],'github.com/jerloo/funny')
