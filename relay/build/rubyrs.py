def firstlang(s):
 assert s.endswith('\n') and '\r' not in s and "FL_END" not in s
 assert '__AT__' not in s and '__PC__' not in s
 return "Print <<'FL_END'.gsub('__AT__','@').gsub('__PC__','%')\n"+s.replace('@','__AT__').replace('%','__PC__')+"FL_END\n"
wrap={'firstlang':firstlang}
labels={'firstlang':['First-Lang','geekaholic/first-lang']}
def register(reg):
 reg('firstlang','ruby',['--disable-gems','/tools/rubyrs/main.rb'],[('Println 6 * 7\n','42\n'),('For i = 1 To 3\nPrint i\nEnd\n','123'),(firstlang('a"b\\c🐍\n'),'a"b\\c🐍\n')],'github.com/geekaholic/first-lang')
