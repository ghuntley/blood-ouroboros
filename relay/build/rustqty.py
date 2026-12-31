def sprocket(s):
 assert s.isascii()
 if '"' not in s:return '"'+s+'";\n'
 return "'"+s.replace("'", "';\"'\";'")+"';\n"
wrap={'sprocket':sprocket}
labels={'sprocket':['Sprocket','mrrogge/sprocket']}
def register(reg):
 reg('sprocket','rustqty',[],[('tag foo:i32 := 42; foo;','42'),('9 + 64 / 8 - 100;','-83'),('19 < 20;','true'),("'relay';' bytes';",'relay bytes')],'github.com/mrrogge/sprocket')
