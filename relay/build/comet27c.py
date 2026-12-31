def webl(s):
 return 'var message = `'+s.replace('`','` + "`" + `')+'`; Print(message)\n'
wrap={'webl':webl}
labels={'webl':['WebL','Original WebL scalar control flow / Python WASI']}
tests=[('var x = 7; PrintLn(6 * x)','42\n'),('var n = 3; while n > 0 do Print(n); n = n - 1 end','321'),('var y = 8; if y < 0 then Print(1) else Print("a",y + 2) end','a10')]
invalid=['while 1 do Print(2)','var x = ;']
def register(reg):
 reg('webl','python',['-B','/tools/comet27c/webl.py'],tests,'pldb.io/concepts/webl.html')
