def baselang(s):
 assert '\0' not in s
 t=s
 assert t.isascii()
 t=t.replace('\\','\\\\').replace('"','\\"').replace('#','",35,"').replace('\n','\\n')
 return '.main\npush data\n.loop\nduplicate\nread\nduplicate\npush done\nbetz\nout\npush 1\nadd\npush loop\njump\n.done\ndiscard\ndiscard\nhalt\n.data "'+t+'",0\n'
wrap={'baselang':baselang}
labels={'baselang':['Base','mogest/base-lang']}
def register(reg):
 reg('baselang','ruby',['--disable-gems','/tools/rubybse/main.rb'],[('push 6\npush 7\nmultiply\nout\nhalt\n','*'),('push 65\npush v\nwrite\npush v\nread\nout\nhalt\n.v 0\n','A'),(baselang('ab"\\#\n'),'ab"\\#\n')],'github.com/mogest/base-lang')
