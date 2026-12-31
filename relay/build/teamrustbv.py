def q(s):
 return ' + "\'" + '.join("'"+t+"'" for t in s.split("'"))
wrap={'blots':q,'zenexpr':q}
labels={'blots':['Blots','blots-core'],'zenexpr':['Zen Expression','zen-expression']}
def register(reg):
 reg('blots','teamrustbv',['blots'],[('output x = 6*7','42.0'),('"one" + "two"','onetwo')],'github.com/paul-russo/blots-lang')
 reg('zenexpr','teamrustbv',['zenexpr'],[('6 * 7','42'),('upper("ab")','AB')],'github.com/gorules/zen')
