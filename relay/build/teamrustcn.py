def openjd(s):
 return "'"+s.encode('unicode_escape').decode().replace("'",r"\x27").replace('"',r"\x22")+"'\n"
wrap={'openjd':openjd}
labels={'openjd':['OpenJD EXPR','openjd-expr']}
def register(reg):
 reg('openjd','teamrustcn',[],[('6 * 7','42'),("'ab' + 'cd'",'abcd')],'github.com/OpenJobDescription/openjd-rs')
