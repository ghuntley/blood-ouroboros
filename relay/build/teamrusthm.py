def mocklang(s):
 x=s.replace(chr(92),chr(92)*2).replace('"',chr(92)+'"')
 return 'x = "'+x+'"\nx\n'
wrap={'mocklang':mocklang}
labels={'mocklang':['Mock Lang','alago1/mock_lang']}
def register(reg):
 reg('mocklang','teamrusthm',[],[('x = 6\nx * 7','42'),('x = "Hi"\nx','Hi'),('x = "a\nb"\nx','a\nb')],'github.com/alago1/mock_lang')
