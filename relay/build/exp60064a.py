import json

D = '__INSERT_TABLE__'
KEY = 'byacc60064'
NAME = 'byacc'
REF = 'en.wikipedia.org/wiki/Berkeley_Yacc'


class Source(str):
    pass


def _c_escape(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunk_fputs(s, size=65536):
    if not s:
        return ''
    parts = []
    for i in range(0, len(s), size):
        parts.append('    fputs("' + _c_escape(s[i:i + size]) + '", stdout);\n')
    return ''.join(parts)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        '%{\n'
        '#include <stdio.h>\n'
        'int yylex(void);\n'
        'void yyerror(const char *s);\n'
        '%}\n'
        '%%\n'
        'start : {\n'
        + _chunk_fputs(left)
        + '    fputs("' + D + '", stdout);\n'
        + _chunk_fputs(right)
        + '} ;\n'
        '%%\n'
        'int yylex(void) { return 0; }\n'
        'void yyerror(const char *s) { (void)s; }\n'
        'int main(void) { return yyparse(); }\n'
    )
    res = Source(code)
    res.raw = raw
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = '@@BYACC_SLOT@@'
    while slot in t:
        slot = '@' + slot + '@'
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = '@@BYACC_SLOT@@'
    while slot in t:
        slot = '@' + slot + '@'
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


labels = {
    KEY: [
        NAME,
        'Berkeley Yacc LALR(1) parser generator (.y declarations, precedence, BNF rules, C semantic actions, yylex/main) / CPython WASI',
    ]
}

wrap = {KEY: emit}

tests = [
    (
        """%{
#include <stdio.h>
#include <ctype.h>
int yylex(void);
void yyerror(const char *s);
static const char *src = "3 + 4 * (2 - -5)";
%}
%token NUM
%left '+' '-'
%left '*' '/'
%right UMINUS
%%
prog : expr { printf("%d\\n", $1); } ;
expr : expr '+' expr { $$ = $1 + $3; }
     | expr '-' expr { $$ = $1 - $3; }
     | expr '*' expr { $$ = $1 * $3; }
     | expr '/' expr { $$ = $1 / $3; }
     | '-' expr %prec UMINUS { $$ = -$2; }
     | '(' expr ')' { $$ = $2; }
     | NUM { $$ = $1; }
     ;
%%
int yylex(void) {
    while (*src && isspace(*src)) src++;
    if (!*src) return 0;
    if (isdigit(*src)) {
        int v = 0;
        while (isdigit(*src)) { v = v * 10 + (*src - '0'); src++; }
        yylval = v;
        return NUM;
    }
    return *src++;
}
void yyerror(const char *s) { fprintf(stderr, "%s\\n", s); }
int main(void) { return yyparse(); }
""",
        '31\n',
    ),
    (
        """%{
#include <stdio.h>
#include <ctype.h>
int yylex(void);
void yyerror(const char *s);
static const char *inp = "alpha=7;beta=19;";
%}
%union {
    int ival;
    int tag;
}
%token <ival> NUM
%token <tag> AKEY BKEY
%%
items : %empty
      | items pair ';'
      ;
pair : AKEY '=' NUM { printf("alpha:%d|", $3); }
     | BKEY '=' NUM { printf("beta:%d|", $3); }
     ;
%%
int yylex(void) {
    while (*inp && isspace(*inp)) inp++;
    if (!*inp) return 0;
    if (*inp == 'a') { while (isalpha(*inp)) inp++; return AKEY; }
    if (*inp == 'b') { while (isalpha(*inp)) inp++; return BKEY; }
    if (isdigit(*inp)) {
        int v = 0;
        while (isdigit(*inp)) { v = v * 10 + (*inp - '0'); inp++; }
        yylval.ival = v;
        return NUM;
    }
    return *inp++;
}
void yyerror(const char *s) { fprintf(stderr, "%s\\n", s); }
int main(void) {
    int rc = yyparse();
    putchar('\\n');
    return rc;
}
""",
        'alpha:7|beta:19|\n',
    ),
    (
        """%{
#include <stdio.h>
#include <ctype.h>
int yylex(void);
void yyerror(const char *s);
static int regs[26];
static const char *p = "x=5;y=x+3;";
%}
%token VAR NUM
%left '+' '-'
%%
stmts : stmt
      | stmts stmt
      ;
stmt : VAR '=' expr ';' { regs[$1] = $3; }
     ;
expr : expr '+' expr { $$ = $1 + $3; }
     | expr '-' expr { $$ = $1 - $3; }
     | VAR { $$ = regs[$1]; }
     | NUM { $$ = $1; }
     ;
%%
int yylex(void) {
    while (*p && isspace(*p)) p++;
    if (!*p) return 0;
    if (isalpha(*p)) { yylval = *p++ - 'a'; return VAR; }
    if (isdigit(*p)) {
        int v = 0;
        while (isdigit(*p)) { v = v * 10 + (*p - '0'); p++; }
        yylval = v;
        return NUM;
    }
    return *p++;
}
void yyerror(const char *s) { fprintf(stderr, "%s\\n", s); }
int main(void) {
    if (yyparse() != 0) return 1;
    printf("x=%d,y=%d\\n", regs['x' - 'a'], regs['y' - 'a']);
    return 0;
}
""",
        'x=5,y=8\n',
    ),
]

bad = [
    "%%\nstart : MISSING ;\n%%\nint yylex(void){return 0;} int main(void){return yyparse();}\n",
    "%%\nstart : a | b ;\na : 'x' ;\nb : 'x' ;\n%%\nint yylex(void){return 0;} int main(void){return yyparse();}\n",
    """%{
static const char *s = "1 + * 2";
%}
%token NUM
%left '+' '*'
%%
e : e '+' e | e '*' e | NUM ;
%%
int yylex(void) {
    while (*s == ' ') s++;
    if (!*s) return 0;
    if (*s >= '0' && *s <= '9') { s++; return NUM; }
    return *s++;
}
void yyerror(const char *m) { (void)m; }
int main(void) { return yyparse(); }
""",
]


def register(reg):
    reg(KEY, 'python', ['-B', '/tools/exp60064a.py', KEY], tests, REF)
