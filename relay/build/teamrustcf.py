def whisper(s):
 assert s.endswith('\n')
 # The singleton map displays as #{"a" 1}. Slice out the double quote.
 # Whisper's list counts the map's three IR operations, so pad two slots.
 return '[ "'+s[:-1].replace('"','" "')+'" ] "" "" [ #{ "a" 1 } ] "" join 2 3 slice join .\n'
wrap={'whisper':whisper}
labels={'whisper':['Whisper','whisper-lang']}
def register(reg):
 reg('whisper','teamrustcf',[],[('6 7 * .','42\n'),('["ab" "cd"] "-" join .','ab-cd\n')],'github.com/Myoucai/Whisper')
