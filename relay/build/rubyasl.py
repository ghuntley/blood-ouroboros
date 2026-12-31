import json
def asl(s):
 return json.dumps(dict(StartAt='Write',States={'Write':dict(Type='Pass',Result=s,Next='Done'),'Done':dict(Type='Pass',End=True)}),ensure_ascii=False,separators=(',',':'))+'\n'
def choice(n):
 return json.dumps(dict(StartAt='Set',States={
 'Set':dict(Type='Pass',Result={'n':n},Next='Check'),
 'Check':dict(Type='Choice',Choices=[dict(Variable='$.n',NumericGreaterThan=10,Next='High')],Default='Low'),
 'High':dict(Type='Pass',Result='high',End=True),
 'Low':dict(Type='Pass',Result='low',End=True)}))
wrap={'amazonstates':asl}
labels={'amazonstates':['Amazon States Language','hussainpithawala/ruby_slm']}
def register(reg):
 reg('amazonstates','ruby',['--disable-gems','/tools/rubyasl/main.rb'],[(choice(12),'high'),(choice(3),'low'),(asl('a"b\\c🐍\n'),'a"b\\c🐍\n')],'github.com/hussainpithawala/ruby_slm')
