def kolom(s):
 assert s.endswith('\n') and '\r' not in s and 'KLM_END' not in s
 return "লেখো <<'KLM_END'\n"+s+"KLM_END\n"
wrap={'kolom':kolom}
labels={'kolom':['Kolom','smakthe/kolom']}
def register(reg):
 reg('kolom','ruby',['--disable-gems','/tools/rubyrp/main.rb'],[('বলো 6 * 7\n','42\n'),('যদি সত্য\nলেখো "hi"\nশেষ\n','hi'),(kolom('a"b\\c🐍\n'),'a"b\\c🐍\n')],'github.com/smakthe/kolom')
