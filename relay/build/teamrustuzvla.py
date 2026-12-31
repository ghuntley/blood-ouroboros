def vla(s):
 assert '\r' not in s
 return '(&expand "'+s.replace('\\','\\\\').replace('"','\\"')+'")\n'
wrap={'vla':vla}
labels={'vla':['VLA (macro language)','Spreadsheet-Company/Frazaro']}
def register(reg):
 reg('vla','teamrustuzvla',[],[('(*expand 6 7)','42'),('(defmacro (twice a) (&expand a a)) (twice "Hi")','HiHi'),('(&expand "A" (address-expand 2 3))','AC2')],'github.com/Spreadsheet-Company/Frazaro')
