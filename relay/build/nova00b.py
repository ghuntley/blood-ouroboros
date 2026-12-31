def action(s):
 assert s.endswith('\n') and '\r' not in s
 q=next(c for c in '!%&:~@?' if "'"+c not in s)
 return "main() { MESSAGE r"+q+"'"+s[:-1]+"'"+q+"; }\n"
wrap={'lsfusion':action}
labels={'lsfusion':['lsFusion','Zero-argument local properties and MESSAGE action subset / CPython WASI']}
def register(reg):
 reg('lsfusion','python',['-B','/tools/nova00b/action.py'],[
 ("hello { MESSAGE 'This' + ' works'; }","This works\n"),
 ("test() { LOCAL n = INTEGER(); n() <- 2; WHILE n() < 9 DO { MESSAGE n(); n() <- n() * 2; } }","2\n4\n8\n"),
 ("compare { MESSAGE IF 2*3 > 4 THEN 'yes' ELSE 'no'; }","yes\n"),
 ("selectOne() { IF 2+2=4 THEN { MESSAGE 'ok' LOG; } }","ok\n"),
 (action("A'!B\\c\nd\n"),"A'!B\\c\nd\n")],'docs.lsfusion.org/MESSAGE_operator/')
