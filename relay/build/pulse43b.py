def script(body,decl=''):
 return '[Code]\nprocedure InitializeWizard;\n'+('var '+decl+'\n' if decl else '')+'begin\n'+body+'\nend;\n'
def inno(s):
 assert s.endswith('\n') and '\r' not in s
 return script('\n'.join("Log('"+line.replace("'","''")+"');" for line in s[:-1].split('\n')))
wrap={'inno43':inno}
labels={'inno43':['Inno Setup','Local InitializeWizard Pascal script and log subset / CPython WASI']}
controls=[(script("s := 'abc'; Log(UpperCase(s)+'!');","s: String;"),'ABC!\n'),(script("Log(IntToStr(2+3*4));"),'14\n'),(script("Log(Copy('hello',2,3));"),'ell\n'),(inno("a'b\n\n"),"a'b\n\n")]
def register(reg):reg('inno43','python',['-B','/tools/pulse43b/inno.py'],controls,'jrsoftware.org/ishelp/topic_scriptevents.htm')
