import json
def sparql(s):
    literal=json.dumps(s).replace(';','\\u003b').replace('_FOR','\\u005fFOR')
    return 'SELECT ?s WHERE { VALUES ?s { '+literal+' } }'
def dofor(s):
    assert ';' not in s and '_FOR' not in s and '\n' not in s
    return 'DO SET STR '+s+'_FOR OUTPUT;\n'
wrap={'sparql':sparql,'dofor':dofor}
labels={'sparql':['SPARQL','SPARQL 1.1 SELECT over inline data / Python WASI'],
        'dofor':['DoFor','DoFor commands, labels and conditions / Python WASI']}
refs={'sparql':'www.w3.org/TR/sparql11-query/','dofor':'esolangs.org/w/index.php?title=DoFor&oldid=85270'}
controls={
'sparql':[
('SELECT ?r WHERE { VALUES ?x { "ax" "ab" "b" } FILTER (STRSTARTS(?x,"a")) BIND (UCASE(?x) AS ?r) } ORDER BY ?r','AB\nAX'),
('SELECT DISTINCT (CONCAT(?x, ":", ?y) AS ?z) WHERE { VALUES ?x { "A" "B" "B" } VALUES ?x { "B" } VALUES ?y { "1" "2" } }','B:1\nB:2'),
('SELECT (SUBSTR(LCASE("ABCD"), 2, 2) AS ?s) WHERE {}','bc'),
(sparql('a";_FOR\n'),'a";_FOR\n')],
'dofor':[
('DO SET INT 1_FOR N; DO SET INT 4_FOR END; LABEL REPEAT; DO SET VAR N_FOR OUTPUT; DO ADD INT 1_FOR N; DO SET CON N<END_FOR C; IF(C){ GOTO REPEAT; };','123'),
('DO SET STR Hello_FOR S;DO ADD STR ! _FOR S;DO SET VAR S_FOR OUTPUT;DO SET VAR S_FOR OUTPUT;','Hello! Hello! '),
('DO SET INT 1_FOR A; DO SET INT 2_FOR B; DO SET CON A=B_FOR TEST; IF(TEST){DO SET STR X_FOR OUTPUT;}; DO ADD VAR A_FOR B; DO SET VAR B_FOR OUTPUT;','3'),
(dofor('abc'),'abc')]}
negative={'sparql':'SELECT ?s WHERE { VALUES ?s { "hello" }','dofor':'DO SET VAR MISSING_FOR OUTPUT;'}
def register(reg):
    for k in wrap:
        reg(k,'python',['-B','/tools/nova36a/'+k+'.py'],controls[k],refs[k])
