import re
def rsh(s):
 assert '@DQ@' not in s and '@LF@' not in s
 s=s.replace('"','@DQ@').replace('\n','@LF@')
 raw='[['+re.sub(r'\]{2,}|\]+\Z',lambda m:"]] ++ '"+m[0]+"' ++ [[",s)+']]'
 return "replace(replace("+raw+",'@DQ@',str([''])[1]),'@LF@','\\n')\n"
wrap={'rsh':rsh}
labels={'rsh':['RSH','RobertFlexx/RSH']}
def register(reg):
 reg('rsh','ruby',['--disable-gems','/tools/rubyrsh/main.rb'],[('6 * 7','42'),('[1, 2, 7][2]','7'),(rsh('hello]]"a🐍\\\n'),'hello]]"a🐍\\\n')],'github.com/RobertFlexx/RSH')
