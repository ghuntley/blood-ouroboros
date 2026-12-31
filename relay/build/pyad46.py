import json
def erlang(s):
 assert all(ord(c)>=32 or c in '\r\n\t' for c in s)
 return '#!/usr/bin/env escript\nmain([]) -> Text = '+json.dumps(s,ensure_ascii=False)+', io:put_chars(Text).\n'
wrap={'erlang':erlang}
labels={'erlang':['Erlang','Original escript subset / Python WASI']}
def register(reg):
 reg('erlang','python',['-B','/tools/pyad46/run.py'],[('main([]) -> io:put_chars(integer_to_list(f(5))).\nf(0) -> 1; f(N) -> N * f(N-1).','120'),('main(_) -> A = [97,98], A = "ab", io:put_chars(lists:reverse(A) ++ "c").','bac'),(erlang('a"\\b\n'),'a"\\b\n')],'www.erlang.org/docs/27/apps/erts/escript_cmd.html')
