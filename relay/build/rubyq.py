def hfq(s):
 assert s.endswith('\n') and not s[:-1].endswith(('\n','\\'))
 return "puts('"+s[:-1].replace("'","\\'")+"');\n"
wrap={'hfq':hfq}
labels={'hfq':['Q (hf)','hf/q']}
def register(reg):
 reg('hfq','ruby',['--disable-gems','/tools/rubyq/main.rb'],[('puts(6 * 7);','42\n'),('a <: 11; puts(a + 5);','16\n'),(hfq("hi'🐍\\'x\n"),"hi'🐍\\'x\n")],'github.com/hf/q')
