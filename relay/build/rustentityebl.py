import json
def entityebl(s):
 return 'module relay { state ready (default) { when true { print('+json.dumps(s,ensure_ascii=False)+') } } }\n'
wrap={'entityebl':entityebl}
labels={'entityebl':['Entity Behavior Language','AlanSCorreia/entity-lang']}
def register(reg):
 reg('entityebl','rustentityebl',[],[
 ('module demo { state idle (default) { when true { print(6 * 7) } } }\n','42'),
 ('module demo { state idle (default) { when false { print(0) } when 2 < 3 { print("answer ", 4 + 5) } } }\n','answer 9'),
 (entityebl('a"b\\c\n世界\n'),'a"b\\c\n世界\n')
 ],'github.com/AlanSCorreia/entity-lang')
