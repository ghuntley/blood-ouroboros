def dokuraku(s):
 return '(princ "'+s.replace('"','")(princ #\\")(princ "')+'")\n'
wrap={'dokuraku':dokuraku}
labels={'dokuraku':['Dokuraku','jajimajp/dokuraku']}
def register(reg):
 reg('dokuraku','ruby',['--disable-gems','/tools/rubyrn/main.rb'],[('(princ (* 6 7))','42'),('(defparameter i 0)(while (< i 3) (progn (princ i) (setq i (+ 1 i))))\n','012'),(dokuraku('a"b\\c🐍\n'),'a"b\\c🐍\n')],'github.com/jajimajp/dokuraku')
