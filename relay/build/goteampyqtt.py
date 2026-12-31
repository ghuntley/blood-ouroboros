def rubyshell(s):
 assert s.endswith('\n')
 return "puts '"+s[:-1].replace('\\','\\\\').replace("'",chr(92)+"'")+"'\n"
wrap={'rubyshell':rubyshell}
labels={'rubyshell':['Ruby Shell Script','Clippy-Videos-Inc/Ruby-Shell-Script']}
def register(reg):
 reg('rubyshell','python',['-B','/tools/goteampyqtt/rssrun.py'],[('puts len([1, 2, 3]) * 14','42\n'),('puts last_status() + 17','17\n'),(rubyshell("a'b\nc\\d\n"),"a'b\nc\\d\n")],'github.com/Clippy-Videos-Inc/Ruby-Shell-Script')
