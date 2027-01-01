#!/usr/bin/env python3
"""Offline CPython WASI interpreter for SynesthesiaLisp (github.com/nbardy/SynesthesiaLisp).

Implements the upstream `src/super_prompt.lark` grammar and `src/super_prompt.py`
pure-offline semantics:
  - `(let ^{:k v ...} [name expr ...] body)`
  - `(str expr+)` with `{var}` / `{var:full}` interpolation (no LLM call)
  - `(if cond then else)`
  - `(cond test expr ...)`
  - `(case key "lit" expr ...)`
  - `(and expr+)` / `(or expr+)`
  - `(+ a b)`, `(- a b)`, `(* a b)`, `(/ a b)`, `(= a b)`
  - `(> a b)`, `(< a b)`, `(>= a b)`, `(<= a b)`
  - `(~= a b)` fuzzy case-insensitive substring/equality match
  - `(? expr)` loose boolean conformity
Bare string expressions outside `(str ...)` are LLM prompt nodes (`StringGen`)
and are refused in offline mode (exit 1, empty stdout).
"""

import re
import sys

TRUTHY_VALUES = frozenset(
    {"yes", "y", "true", "t", "1", "1.0", "on", "enable", "enabled"}
)
FALSEY_VALUES = frozenset(
    {"no", "n", "false", "f", "0", "0.0", "none", "[]", "{}", "", "null", "nil", "na", "nan", "n/a"}
)

_TOKEN_RE = re.compile(
    r"""
      (?P<WS>[ \t\r\n,]+)
    | (?P<COMMENT>;[^\n]*)
    | (?P<META>\^\{)
    | (?P<LPAREN>\()
    | (?P<RPAREN>\))
    | (?P<LBRACK>\[)
    | (?P<RBRACK>\])
    | (?P<LBRACE>\{)
    | (?P<RBRACE>\})
    | (?P<KW>:[A-Za-z][A-Za-z0-9_-]*)
    | (?P<NUMBER>-?\d+(?:\.\d+)?)
    | (?P<SYM>[A-Za-z*+!_?<>=%&~/-][A-Za-z0-9*+!_?<>=%&~/-]*)
    """,
    re.VERBOSE,
)

_ESCAPE_RE = re.compile(r'\\(\\|"|n|r|t|0|x[0-9a-fA-F]{2})')
_SIMPLE_ESCAPES = {
    "\\": "\\",
    '"': '"',
    "n": "\n",
    "r": "\r",
    "t": "\t",
    "0": "\x00",
}


class SynesthesiaError(Exception):
    pass


def _unescape_string(raw: str) -> str:
    inner = raw[1:-1]
    if "\\" not in inner:
        return inner

    out = []
    pos = 0
    n = len(inner)
    while pos < n:
        bs = inner.find("\\", pos)
        if bs < 0:
            out.append(inner[pos:])
            break
        if bs > pos:
            out.append(inner[pos:bs])
        if bs + 1 >= n:
            raise SynesthesiaError("unterminated escape sequence")
        ch = inner[bs + 1]
        if ch in _SIMPLE_ESCAPES:
            out.append(_SIMPLE_ESCAPES[ch])
            pos = bs + 2
        elif ch == "x":
            if bs + 3 >= n:
                raise SynesthesiaError("truncated \\x escape")
            hx = inner[bs + 2 : bs + 4]
            try:
                out.append(chr(int(hx, 16)))
            except ValueError as exc:
                raise SynesthesiaError(f"invalid \\x escape: {hx}") from exc
            pos = bs + 4
        else:
            raise SynesthesiaError(f"unsupported escape: \\{ch}")
    return "".join(out)


def tokenize(src: str):
    tokens = []
    pos = 0
    n = len(src)
    while pos < n:
        if src[pos] == '"':
            i = pos + 1
            while True:
                q = src.find('"', i)
                if q < 0:
                    raise SynesthesiaError("unterminated string literal")
                bs = q - 1
                while bs >= pos + 1 and src[bs] == '\\':
                    bs -= 1
                if (q - 1 - bs) % 2 == 0:
                    tokens.append(("STRING", src[pos : q + 1]))
                    pos = q + 1
                    break
                i = q + 1
            continue
        m = _TOKEN_RE.match(src, pos)
        if m is None:
            raise SynesthesiaError(f"unexpected character at offset {pos}: {src[pos:pos+16]!r}")
        kind = m.lastgroup
        pos = m.end()
        if kind in ("WS", "COMMENT"):
            continue
        tokens.append((kind, m.group()))
    return tokens


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.n = len(tokens)

    def peek(self):
        return self.tokens[self.pos] if self.pos < self.n else (None, None)

    def pop(self, expected=None):
        if self.pos >= self.n:
            raise SynesthesiaError(f"unexpected EOF (expected {expected})")
        tok = self.tokens[self.pos]
        if expected is not None and tok[0] != expected:
            raise SynesthesiaError(f"expected {expected}, found {tok}")
        self.pos += 1
        return tok

    def parse_program(self):
        expr = self.parse_expr()
        if self.pos != self.n:
            raise SynesthesiaError(f"trailing tokens starting at {self.tokens[self.pos]}")
        return expr

    def parse_expr(self):
        kind, text = self.peek()
        if kind == "LPAREN":
            return self.parse_sexp()
        if kind == "STRING":
            self.pop()
            return ("string", _unescape_string(text))
        if kind == "NUMBER":
            self.pop()
            return ("num", float(text) if "." in text else int(text))
        if kind == "SYM":
            self.pop()
            return ("name", text)
        raise SynesthesiaError(f"unexpected token in expression: {(kind, text)}")

    def parse_meta_value(self):
        kind, text = self.peek()
        if kind == "STRING":
            self.pop()
            return _unescape_string(text)
        if kind == "NUMBER":
            self.pop()
            return float(text) if "." in text else int(text)
        if kind == "LBRACK":
            self.pop()
            items = []
            while self.peek()[0] != "RBRACK":
                items.append(self.parse_meta_value())
            self.pop("RBRACK")
            return items
        if kind == "LBRACE":
            self.pop()
            return self._parse_dict_body()
        raise SynesthesiaError(f"unexpected metadata value token: {(kind, text)}")

    def _parse_dict_body(self):
        d = {}
        while self.peek()[0] != "RBRACE":
            _, kw = self.pop("KW")
            d[kw[1:]] = self.parse_meta_value()
        self.pop("RBRACE")
        return d

    def parse_sexp(self):
        self.pop("LPAREN")
        kind, op = self.peek()
        if kind != "SYM":
            raise SynesthesiaError(f"s-expression must start with an operator, got {(kind, op)}")
        self.pop()

        if op == "let":
            meta = None
            if self.peek()[0] == "META":
                self.pop()
                meta = self._parse_dict_body()
            self.pop("LBRACK")
            bindings = []
            while self.peek()[0] != "RBRACK":
                _, bname = self.pop("SYM")
                bval = self.parse_expr()
                bindings.append((bname, bval))
            self.pop("RBRACK")
            body = self.parse_expr()
            self.pop("RPAREN")
            return ("let", meta, bindings, body)

        if op == "cond":
            clauses = []
            while self.peek()[0] != "RPAREN":
                cond = self.parse_expr()
                val = self.parse_expr()
                clauses.append((cond, val))
            self.pop("RPAREN")
            if not clauses:
                raise SynesthesiaError("cond requires at least one clause")
            return ("cond", clauses)

        if op == "case":
            key = self.parse_expr()
            clauses = []
            while self.peek()[0] != "RPAREN":
                match_expr = self.parse_expr()
                val = self.parse_expr()
                clauses.append((match_expr, val))
            self.pop("RPAREN")
            if not clauses:
                raise SynesthesiaError("case requires at least one clause")
            return ("case", key, clauses)

        args = []
        while self.peek()[0] != "RPAREN":
            args.append(self.parse_expr())
        self.pop("RPAREN")

        if op == "if":
            if len(args) not in (2, 3):
                raise SynesthesiaError(f"if expects 2 or 3 arguments, got {len(args)}")
            return ("if", args[0], args[1], args[2] if len(args) == 3 else None)
        if op in ("and", "or"):
            if not args:
                raise SynesthesiaError(f"{op} requires at least 1 argument")
            return (op, args)
        if op in ("+", "-", "*", "/", "=", ">", "<", ">=", "<=", "~="):
            if len(args) != 2:
                raise SynesthesiaError(f"{op} expects 2 arguments, got {len(args)}")
            return ("bin", op, args[0], args[1])
        if op == "str":
            if not args:
                raise SynesthesiaError("str requires at least 1 argument")
            return ("str", args)
        if op == "?":
            if len(args) != 1:
                raise SynesthesiaError(f"? expects 1 argument, got {len(args)}")
            return ("question", args[0])
        raise SynesthesiaError(f"unknown SynesthesiaLisp form: {op}")


def _build_str(s: str, env: dict) -> str:
    if not env or "{" not in s:
        return s
    out = []
    idx = 0
    n = len(s)
    while idx < n:
        lb = s.find("{", idx)
        if lb < 0:
            out.append(s[idx:])
            break
        if lb > idx:
            out.append(s[idx:lb])
        rb = s.find("}", lb + 1)
        if rb < 0:
            out.append(s[lb:])
            break
        token = s[lb + 1 : rb]
        if ":" in token:
            var_name, _modifier = token.split(":", 1)
        else:
            var_name = token
        if var_name in env:
            out.append(_stringify(env[var_name]))
        else:
            out.append(s[lb : rb + 1])
        idx = rb + 1
    return "".join(out)


def _stringify(val) -> str:
    if val is None:
        return ""
    if isinstance(val, bool):
        return "true" if val else "false"
    return str(val)


def _loose_bool(val) -> bool:
    if isinstance(val, bool):
        return val
    s = _stringify(val).strip().lower()
    if s in TRUTHY_VALUES:
        return True
    if s in FALSEY_VALUES:
        return False
    raise SynesthesiaError(f"cannot coerce to loose boolean: {val!r}")


def eval_node(node, env: dict):
    tag = node[0]
    if tag == "num":
        return node[1]
    if tag == "name":
        name = node[1]
        if name == "true":
            return True
        if name == "false":
            return False
        if name not in env:
            raise SynesthesiaError(f"unbound variable: {name}")
        return env[name]
    if tag == "string":
        raise SynesthesiaError(
            "bare string literals invoke an LLM prompt in SynesthesiaLisp; use (str ...) for pure offline strings"
        )
    if tag == "str":
        parts = []
        for child in node[1]:
            if child[0] == "string":
                parts.append(_build_str(child[1], env))
            else:
                parts.append(_stringify(eval_node(child, env)))
        return "".join(parts)
    if tag == "let":
        _, _meta, bindings, body = node
        local = dict(env)
        for bname, bexpr in bindings:
            local[bname] = eval_node(bexpr, local)
        return eval_node(body, local)
    if tag == "if":
        _, cond, then_e, else_e = node
        if eval_node(cond, env):
            return eval_node(then_e, env)
        return eval_node(else_e, env) if else_e is not None else None
    if tag == "cond":
        for c_expr, v_expr in node[1]:
            if eval_node(c_expr, env):
                return eval_node(v_expr, env)
        return None
    if tag == "case":
        _, key_expr, clauses = node
        key = eval_node(key_expr, env)
        for m_expr, v_expr in clauses:
            match_val = m_expr[1] if m_expr[0] == "string" else eval_node(m_expr, env)
            if key == match_val:
                return eval_node(v_expr, env)
        return None
    if tag == "and":
        res = True
        for child in node[1]:
            res = eval_node(child, env)
            if not res:
                return res
        return res
    if tag == "or":
        res = False
        for child in node[1]:
            res = eval_node(child, env)
            if res:
                return res
        return res
    if tag == "question":
        inner = node[1]
        val = inner[1] if inner[0] == "string" else eval_node(inner, env)
        return _loose_bool(val)
    if tag == "bin":
        _, op, lhs, rhs = node
        if op == "~=":
            a = lhs[1] if lhs[0] == "string" else _stringify(eval_node(lhs, env))
            b = rhs[1] if rhs[0] == "string" else _stringify(eval_node(rhs, env))
            needle = a.strip().lower()
            hay = b.strip().lower()
            return needle == hay or (needle != "" and needle in hay)
        a = eval_node(lhs, env)
        b = eval_node(rhs, env)
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            if b == 0:
                raise SynesthesiaError("division by zero")
            return a // b if isinstance(a, int) and isinstance(b, int) else a / b
        if op == "=":
            return a == b
        if op == ">":
            return a > b
        if op == "<":
            return a < b
        if op == ">=":
            return a >= b
        if op == "<=":
            return a <= b
    raise SynesthesiaError(f"unsupported AST node: {tag}")


def run_source(src: str) -> bytes:
    tokens = tokenize(src)
    if not tokens:
        raise SynesthesiaError("empty SynesthesiaLisp source")
    ast = Parser(tokens).parse_program()
    result = eval_node(ast, {})
    return _stringify(result).encode("utf-8")


def main():
    raw = sys.stdin.buffer.read()
    try:
        src = raw.decode("utf-8")
        out = run_source(src)
    except Exception as exc:
        sys.stderr.write(f"SynesthesiaLisp error: {exc}\n")
        sys.exit(1)
    sys.stdout.buffer.write(out)
    sys.stdout.buffer.flush()


if __name__ == "__main__":
    main()
