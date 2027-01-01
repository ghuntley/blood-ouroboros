"""Verified collapse barriers for M4 G23+ DEFLATE-anchored chains."""

import re
from collections import Counter

D = "__INSERT_TABLE__"
_S1_SUF = frozenset("VWXAB0123456789qrstuvwxQRSTUYZcdef")
_BPE_ALPHA = "GHIJKLMNOPabghij"
_BPE_BAD_FIRST = _S1_SUF | frozenset(_BPE_ALPHA) | frozenset("*")


def encode_collapse(raw, p_choices="~@#%&=,:;", escape_tab=True, min_len_collapse=True, min_bpe_len=120_000):
    avail = [c for c in p_choices if c not in raw]
    p_escaped = False
    if avail:
        p = avail[0]
        s = raw
    else:
        p = min(p_choices, key=raw.count)
        s = raw.replace(p, p + "*")
        p_escaped = True
    tokens = []
    pats = [
        (p + "V", "\\" * 32768),
        (p + "W", "\\" * 8192),
        (p + "X", "\\" * 2048),
        (p + "A", "\\" * 512),
        (p + "B", "\\" * 128),
        (p + "0", "\\" * 32),
        (p + "1", "\\" * 8),
        (p + "2", "\\" * 2),
        (p + "3", "\\"),
        (p + "q", "'" * 32768),
        (p + "r", "'" * 8192),
        (p + "s", "'" * 2048),
        (p + "t", "'" * 512),
        (p + "u", "'" * 128),
        (p + "v", "'" * 32),
        (p + "w", "'" * 8),
        (p + "x", "'" * 2),
        (p + "5", "'"),
        (p + "Q", '"' * 32768),
        (p + "R", '"' * 8192),
        (p + "S", '"' * 2048),
        (p + "T", '"' * 512),
        (p + "U", '"' * 128),
        (p + "Y", '"' * 32),
        (p + "Z", '"' * 8),
        (p + "9", '"' * 2),
        (p + "4", '"'),
        (p + "6", "\n"),
        (p + "7", "\r"),
        (p + "c", "{"),
        (p + "d", "}"),
        (p + "e", "$"),
        (p + "f", "#"),
    ]
    if escape_tab:
        pats.append((p + "8", "\t"))
    for tok, pat in pats:
        if pat in s and pat != p:
            s = s.replace(pat, tok)
            tokens.append((tok, pat))
    if min_len_collapse and len(s) > min_bpe_len:
        q_avail = [c for c in (p_choices + "!^?;|") if c != p and c not in s]
        q_escaped = False
        if q_avail:
            q = q_avail[0]
        else:
            q = min((c for c in p_choices if c != p), key=s.count)
            s = s.replace(q, q + "*")
            q_escaped = True
        tok_pool = [f"{q}{a}{b}" for a in _BPE_ALPHA for b in _BPE_ALPHA]
        t_idx = 0
        bpe_ops = []
        for L in (1024, 512, 256, 128, 64, 32, 16):
            while len(s) > 40_000 and t_idx < len(tok_pool):
                n = len(s)
                if n <= L:
                    break
                step = max(1, (n - L) // 300)
                cands = Counter()
                for idx in range(0, n - L, step):
                    if s[idx] in _BPE_BAD_FIRST:
                        continue
                    if idx >= 1 and (s[idx - 1] == p or s[idx - 1] == q):
                        continue
                    if idx >= 2 and s[idx - 2] == q:
                        continue
                    j = idx + L
                    while j > idx + 4 and (s[j - 1] == p or s[j - 1] == q or (j >= 2 and s[j - 2] == q)):
                        j -= 1
                    if j - idx < 6:
                        continue
                    sub = s[idx:j]
                    if D in sub:
                        continue
                    cands[sub] += 1
                if not cands:
                    break
                best_gain = 0
                best_pat = None
                for pat, _ in cands.most_common(2):
                    if pat[-1] == p or pat[-1] == q or (len(pat) >= 2 and pat[-2] == q):
                        continue
                    cnt = s.count(pat)
                    gain = cnt * (len(pat) - 3) - (len(pat) + 25)
                    if gain > best_gain:
                        best_gain = gain
                        best_pat = pat
                if best_gain < 800:
                    break
                tok = tok_pool[t_idx]
                t_idx += 1
                s = s.replace(best_pat, tok)
                bpe_ops.append((tok, best_pat))
        pre_ops = list(reversed(bpe_ops))
        if q_escaped:
            pre_ops.append((q + "*", q))
        if pre_ops:
            tokens.append(("__BPE__", pre_ops))
    if p_escaped:
        tokens.append(("__POST__", [(p + "*", p)]))
    assert s.count(D) == 1
    return p, s, tokens


def chained_ops(p, tokens):
    ops = []
    post_ops = []
    used = set()
    for tok, pat in tokens:
        if tok == "__BPE__":
            ops.extend(pat)
        elif tok == "__POST__":
            post_ops.extend(pat)
        else:
            used.add(tok)
    for group_chain, final_tok, final_ch in [
        ([(p+"V", p+"W"), (p+"W", p+"X"), (p+"X", p+"A"), (p+"A", p+"B"), (p+"B", p+"0"), (p+"0", p+"1"), (p+"1", p+"2")], p+"2", p+"3"),
        ([(p+"q", p+"r"), (p+"r", p+"s"), (p+"s", p+"t"), (p+"t", p+"u"), (p+"u", p+"v"), (p+"v", p+"w"), (p+"w", p+"x")], p+"x", p+"5"),
        ([(p+"Q", p+"R"), (p+"R", p+"S"), (p+"S", p+"T"), (p+"T", p+"U"), (p+"U", p+"Y"), (p+"Y", p+"Z"), (p+"Z", p+"9")], p+"9", p+"4"),
    ]:
        for k, nxt in group_chain:
            if k in used:
                ops.append((k, nxt * 4))
                used.add(nxt)
        if final_tok in used:
            ops.append((final_tok, final_ch * 2))
            used.add(final_ch)
    for k, val in [
        (p + "3", "\\"),
        (p + "4", '"'),
        (p + "5", "'"),
        (p + "6", "\n"),
        (p + "7", "\r"),
        (p + "8", "\t"),
        (p + "c", "{"),
        (p + "d", "}"),
        (p + "e", "$"),
        (p + "f", "#"),
    ]:
        if k in used:
            ops.append((k, val))
    ops.extend(post_ops)
    return ops


def encode_1pass(raw, p_choices="~@#%&=,:;!^$?"):
    p = None
    for c in p_choices:
        if c not in raw:
            p = c
            break
    if p is None:
        p = p_choices[0]
        s = raw.replace(p, p + p)
    else:
        s = raw
    for tok, pat in [
        (p + "V", "\\" * 32768),
        (p + "W", "\\" * 8192),
        (p + "X", "\\" * 2048),
        (p + "A", "\\" * 512),
        (p + "B", "\\" * 128),
        (p + "C", "\\" * 32),
        (p + "D", "\\" * 8),
        (p + "E", "\\" * 2),
        (p + "F", "\\"),
        (p + "G", '"'),
        (p + "H", "'"),
        (p + "I", "\n"),
        (p + "J", "\r"),
        (p + "K", "\t"),
    ]:
        if pat in s:
            s = s.replace(pat, tok)
    assert s.count(D) == 1
    return p, s


def esc_dq(s):
    return (
        s.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )


def esc_sq(s):
    return (
        s.replace("\\", "\\\\")
        .replace("'", "\\'")
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )


def esc_re_dq(s):
    return esc_dq(s.replace("\\", "\\\\"))


def esc_re_sq(s):
    return esc_sq(s.replace("\\", "\\\\"))


def esc_dq_hex(s):
    return esc_dq(s).replace("{", "\\x7b").replace("$", "\\x24")


def esc_dq_bs(s):
    return esc_dq(s).replace("{", "\\{").replace("$", "\\$")


def _strip_lf(raw):
    if not raw.endswith("\n"):
        raise ValueError("Barrier requires trailing LF")
    return raw[:-1]


def make_sj(init_s, step_s, out_s, esc=esc_dq, esc_k=None, strip_nl=False, p_choices="~@#%&=,:;", escape_tab=True):
    ek = esc if esc_k is None else esc_k

    def w(raw):
        if strip_nl and not raw.endswith("\n"):
            raise ValueError("Barrier requires trailing LF")
        r = raw[:-1] if strip_nl else raw
        p, body, toks = encode_collapse(r, p_choices, escape_tab)
        ops = chained_ops(p, toks)
        a, b = body.split(D)
        lines = [init_s.replace("{a}", a).replace("{b}", b).replace("{D}", D)]
        for k, v in ops:
            lines.append(step_s.replace("{k}", ek(k)).replace("{v}", esc(v)))
        lines.append(out_s)
        return "\n".join(lines) + "\n"

    w.strip_nl = strip_nl
    return w


def make_ssa(init_s, step_s, out_s, esc=esc_dq, strip_nl=False, p_choices="~@#%&=,:;", escape_tab=True):
    def w(raw):
        if strip_nl and not raw.endswith("\n"):
            raise ValueError("Barrier requires trailing LF")
        r = raw[:-1] if strip_nl else raw
        p, body, toks = encode_collapse(r, p_choices, escape_tab)
        ops = chained_ops(p, toks)
        a, b = body.split(D)
        lines = [init_s.replace("{a}", a).replace("{b}", b).replace("{D}", D)]
        for i, (k, v) in enumerate(ops):
            lines.append(
                step_s.replace("{i}", str(i + 1))
                .replace("{p}", str(i))
                .replace("{k}", esc(k))
                .replace("{v}", esc(v))
            )
        lines.append(out_s.replace("{N}", str(len(ops))))
        return "\n".join(lines) + "\n"

    w.strip_nl = strip_nl
    return w


def make_expr(init_s, step_s, end_s, esc=esc_dq, strip_nl=False, p_choices="~@#%&=,:;", escape_tab=True):
    def w(raw):
        if strip_nl and not raw.endswith("\n"):
            raise ValueError("Barrier requires trailing LF")
        r = raw[:-1] if strip_nl else raw
        p, body, toks = encode_collapse(r, p_choices, escape_tab)
        ops = chained_ops(p, toks)
        a, b = body.split(D)
        cur = init_s.replace("{a}", a).replace("{b}", b).replace("{D}", D)
        for k, v in ops:
            cur = step_s.replace("{e}", cur).replace("{k}", esc(k)).replace("{v}", esc(v))
        return end_s.replace("{e}", cur) + "\n"

    w.strip_nl = strip_nl
    return w


def _titanium_barrier(raw):
    p, body = encode_1pass(raw)
    a, b = body.split(D)
    return f'''public class Main {{
  static String bs(int n) {{
    String r = "";
    int i = 0;
    while (i < n) {{ r = r + "\\\\"; i = i + 1; }}
    return r;
  }}
  static void dec(String s) {{
    String b1 = "\\\\"; String b2 = "\\\\\\\\"; String b8 = bs(8);
    String b32 = bs(32); String b128 = bs(128); String b512 = bs(512);
    String b2048 = bs(2048); String b8192 = bs(8192); String b32768 = bs(32768);
    int i = 0; int n = s.length();
    String buf = "";
    while (i < n) {{
      char c = s.charAt(i);
      if (c == '{p}') {{
        i = i + 1;
        char nx = s.charAt(i);
        if (nx == '{p}') buf = buf + "{p}";
        else if (nx == 'V') buf = buf + b32768;
        else if (nx == 'W') buf = buf + b8192;
        else if (nx == 'X') buf = buf + b2048;
        else if (nx == 'A') buf = buf + b512;
        else if (nx == 'B') buf = buf + b128;
        else if (nx == 'C') buf = buf + b32;
        else if (nx == 'D') buf = buf + b8;
        else if (nx == 'E') buf = buf + b2;
        else if (nx == 'F') buf = buf + b1;
        else if (nx == 'G') buf = buf + "\\"";
        else if (nx == 'H') buf = buf + "'";
        else if (nx == 'I') buf = buf + "\\n";
        else if (nx == 'J') buf = buf + "\\r";
        else buf = buf + "\\t";
      }} else {{
        buf = buf + c;
      }}
      if (buf.length() >= 2048) {{ System.out.print(buf); buf = ""; }}
      i = i + 1;
    }}
    if (buf.length() > 0) System.out.print(buf);
  }}
  public static void main(String[] args) {{
    dec("{a}");
    System.out.print("{D}");
    dec("{b}");
  }}
}}'''


def _vulcan_barrier(raw):
    p, body = encode_1pass(raw)
    a, b = body.split(D)
    po = ord(p)
    return f'''STORE "{a}" TO SA
STORE "{b}" TO SB
STORE "" TO BS2
STORE 0 TO K
STORE CHR(92) TO BS
DO WHILE K < 2
  STORE BS2 + BS TO BS2
  STORE K + 1 TO K
ENDDO
STORE BS2 + BS2 + BS2 + BS2 TO BS8
STORE BS8 + BS8 + BS8 + BS8 TO BS32
STORE BS32 + BS32 + BS32 + BS32 TO BS128
STORE BS128 + BS128 + BS128 + BS128 TO BS512
STORE BS512 + BS512 + BS512 + BS512 TO BS2048
STORE BS2048 + BS2048 + BS2048 + BS2048 TO BS8192
STORE BS8192 + BS8192 + BS8192 + BS8192 TO BS32768
STORE 1 TO PASS
DO WHILE PASS <= 2
  IF PASS = 1
    STORE SA TO CUR
  ELSE
    ?? "{D}"
    STORE SB TO CUR
  ENDIF
  STORE 1 TO I
  STORE LEN(CUR) TO N
  STORE "" TO BUF
  DO WHILE I <= N
    STORE SUBSTR(CUR, I, 1) TO CH
    IF ASC(CH) = {po}
      STORE I + 1 TO I
      STORE SUBSTR(CUR, I, 1) TO NX
      IF ASC(NX) = {po}
        STORE BUF + "{p}" TO BUF
      ELSE
        IF NX = "V"
          STORE BUF + BS32768 TO BUF
        ELSE
          IF NX = "W"
            STORE BUF + BS8192 TO BUF
          ELSE
            IF NX = "X"
              STORE BUF + BS2048 TO BUF
            ELSE
              IF NX = "A"
                STORE BUF + BS512 TO BUF
              ELSE
                IF NX = "B"
                  STORE BUF + BS128 TO BUF
                ELSE
                  IF NX = "C"
                    STORE BUF + BS32 TO BUF
                  ELSE
                    IF NX = "D"
                      STORE BUF + BS8 TO BUF
                    ELSE
                      IF NX = "E"
                        STORE BUF + BS2 TO BUF
                      ELSE
                        IF NX = "F"
                          STORE BUF + BS TO BUF
                        ELSE
                          IF NX = "G"
                            STORE BUF + CHR(34) TO BUF
                          ELSE
                            IF NX = "H"
                              STORE BUF + "'" TO BUF
                            ELSE
                              IF NX = "I"
                                STORE BUF + CHR(10) TO BUF
                              ELSE
                                IF NX = "J"
                                  STORE BUF + CHR(13) TO BUF
                                ELSE
                                  STORE BUF + CHR(9) TO BUF
                                ENDIF
                              ENDIF
                            ENDIF
                          ENDIF
                        ENDIF
                      ENDIF
                    ENDIF
                  ENDIF
                ENDIF
              ENDIF
            ENDIF
          ENDIF
        ENDIF
      ENDIF
    ELSE
      STORE BUF + CH TO BUF
    ENDIF
    IF LEN(BUF) >= 2048
      ?? BUF
      STORE "" TO BUF
    ENDIF
    STORE I + 1 TO I
  ENDDO
  IF LEN(BUF) > 0
    ?? BUF
  ENDIF
  STORE PASS + 1 TO PASS
ENDDO
'''


def _vb_expr(v):
    if v == '"':
        return "Chr(34)"
    if v == "\n":
        return "Chr(10)"
    if v == "\r":
        return "Chr(13)"
    if v == "\t":
        return "Chr(9)"
    return '"' + v + '"'


def _recursor_v(v):
    if v == "\\":
        return "92:chr()"
    if v == "'":
        return "39:chr()"
    if v == '"':
        return "34:chr()"
    if v == "\n":
        return "10:chr()"
    if v == "\r":
        return "13:chr()"
    if v == "\t":
        return "9:chr()"
    return f'"{v}"'


def _ti_barrier(raw):
    if not raw.endswith("\n"):
        raise ValueError("Barrier requires trailing LF")
    p, body, toks = encode_collapse(raw[:-1])
    ops = chained_ops(p, toks)
    a, b = body.split(D)
    a_e = a.replace("{", "\\{").replace("}", "\\}")
    b_e = b.replace("{", "\\{").replace("}", "\\}")
    lines = ['tita s = "' + a_e + '" + "' + D + '" + "' + b_e + '"']
    for k, v in ops:
        lines.append(f'tita s = s | replace "{esc_dq(k)}" with "{esc_dq(v).replace("{", "\\{").replace("}", "\\}")}"')
    lines.append('print s')
    return "\n".join(lines) + "\n"
_ti_barrier.strip_nl = True


def _cskript_barrier(raw):
    if not raw.endswith("\n"):
        raise ValueError("Barrier requires trailing LF")
    p, body, toks = encode_collapse(raw[:-1], p_choices="~@#&=,:;")
    ops = chained_ops(p, toks)
    a, b = body.split(D)
    a_e = a.replace("%", "\\%").replace("{", "\\{")
    b_e = b.replace("%", "\\%").replace("{", "\\{")
    lines = [f'on load:\n    set {{_s}} to "{a_e}{D}{b_e}"']
    for k, v in ops:
        ke = esc_dq(k).replace("%", "\\%").replace("{", "\\{")
        ve = esc_dq(v).replace("%", "\\%").replace("{", "\\{")
        lines.append(f'    set {{_s}} to replace "{ke}" with "{ve}" in {{_s}}')
    lines.append('    print {_s}')
    return "\n".join(lines) + "\n"
_cskript_barrier.strip_nl = True


BARRIERS = {
    "cobrust77036": make_sj('fn main() -> i64:\n    let s: str = "{a}" + "{D}" + "{b}"', '    s = "{v}".join(s.split("{k}"))', '    print(s, end="")\n    return 0'),
    "mamba77052": make_sj('s = "{a}" + "{D}" + "{b}";', 's = replace(s, "{k}", "{v}");', 'say(s);'),
    "arimo79030": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            'package relay;\npublic class Application {\n    public static main() : Void {\n        IO.print(("' + a + '" + "' + D + '" + "' + b + '")' +
            "".join(f'.replace("{esc_dq(k)}", "{esc_dq(v)}")' for k, v in ops) + ');\n    }\n}\n'
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(raw)),
    "shpp81039": make_sj("s = '{a}' + '{D}' + '{b}'", "s = s.replace('{k}', '{v}')", "func __pr() { print(s) }\n__pr()", esc=esc_sq, strip_nl=True),
    "ss82018": make_sj('string s = "{a}" + "{D}" + "{b}";', 's = s.Replace("{k}", "{v}");', 'Console.Write(s);'),
    "notlang82053": make_sj('using Print from "~/os";\nvar s = "{a}" + "{D}" + "{b}";', 's = s.Replace("{k}", "{v}");', 'Print(s, end = "");'),
    "raidenscript82020": make_sj('s = "{a}" + "{D}" + "{b}"', 's = s.split("{k}").join("{v}")', 'print(s)', strip_nl=True),
    "jo84047": make_sj('let s = "{a}" + "{D}" + "{b}";', 's = s.replace("{k}", "{v}", -1);', 'print(s);', strip_nl=True),
    "blueshell85034": make_sj("s := '{a}' + '{D}' + '{b}'", "s := s.replace('{k}', '{v}')", "print s", esc=esc_re_sq, esc_k=lambda s: esc_sq(re.escape(s)), strip_nl=True),
    "katulang87031": make_sj('import "std/strings"\nvar s = "{a}" + "{D}" + "{b}"', 's = strings.replace(s, "{k}", "{v}")', 'print(s)', strip_nl=True),
    "jasu89019": make_sj('var s = "{a}" + "{D}" + "{b}";', 's = s.replace("{k}", "{v}");', 'write(s);', strip_nl=True),
    "anakin89030": make_sj('s = "{a}" + "{D}" + "{b}"', 's = replace(s, "{k}", "{v}")', 'say s', strip_nl=True),
    "xiric84043": make_sj('set s = "{a}" + "{D}" + "{b}"', 'set s = replace(s, "{k}", "{v}")', 'print(s)', strip_nl=True),
    "niva81017": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            's = "' + a + '" + "' + D + '" + "' + b + '"\n' +
            "".join(f's = s replace: "{esc_dq(k)}" with: "{esc_dq(v)}"\n' for k, v in ops) +
            's echo\n'
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(_strip_lf(raw))),
    "lucode82031": make_sj('s = "{a}" + "{D}" + "{b}"', 's = replace "{k}" with "{v}" in s', 'print s', strip_nl=True),
    "lamindz83061": make_sj('let s = "{a}" + "{D}" + "{b}"', 'let s = s.replace("{k}", "{v}")', 'say s', strip_nl=True),
    "maroon84014": make_sj('s = "{a}{D}{b}"', 's = Replace[s]["{k}"]["{v}"]', 'PutStr[s]'),
    "eleet84023": (lambda fn: (setattr(fn, "strip_nl", True), fn)[1])(lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            's = "' + a.replace("%", "\\%") + '" + "' + D + '" + "' + b.replace("%", "\\%") + '"\n' +
            "".join(
                's = s.replace(r"' + re.escape(k).replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t") + '"g, "' + esc_re_dq(v).replace("%", "\\%") + '")\n'
                for k, v in ops
            ) +
            'println(s)\n'
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(_strip_lf(raw)))),
    "nihil82037": make_sj('s = "{a}" + "{D}" + "{b}";', 's = s.split("{k}").join("{v}");', '>> s;'),
    "adib82034": make_sj('var s = "{a}" + "{D}" + "{b}"', 's = join(split(s, "{k}"), "{v}")', 'print(s)', strip_nl=True),
    "setsuna84057": make_sj('let s = "{a}" + "{D}" + "{b}"', 'let s = join(split(s, "{k}"), "{v}")', 'print(s)', strip_nl=True),
    "separan82022": make_sj('SEP:main\ns = "{a}" + "{D}" + "{b}"', 's = join(split(s, "{k}"), "{v}")', 'print s\nEND_SEP:main', strip_nl=True),
    "utah84046": make_sj('let s: string = "{a}" + "{D}" + "{b}";', 's = array.join(string.split(s, "{k}"), "{v}");', 'console.log(s);', strip_nl=True),
    "okolang79020": make_sj('import io;\nimport stru;\nimport arru;\ns := "{a}" + "{D}" + "{b}";', 's = arru::join(stru::split(s, "{k}"), "{v}");', 'io::println(s);', strip_nl=True),
    "otpcl79007": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b, esc_o:
            'set s "' + esc_o(a) + D + esc_o(b) + '"\n' +
            "".join(f'set s [join [split $s "{esc_o(k)}"] "{esc_o(v)}"]\n' for k, v in ops) +
            'print $s\n'
        )(chained_ops(p, toks), *body.split(D), lambda s: esc_dq_bs(s).replace("[", "\\["))
    ))(*encode_collapse(raw)),
    "fakelua79023": make_sj('package "main"\nfunction init()\n    local s = "{a}" .. "{D}" .. "{b}"', '    s = table.concat(string.split(s, "{k}"), "{v}")', '    print(s)\nend', strip_nl=True),
    "fan61019": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            'class Main {\n  static Void main() {\n    Str s := "' + a + '" + "' + D + '" + "' + b + '"\n' +
            "".join(f'    s = s.replace("{esc_dq_hex(k)}", "{esc_dq_hex(v)}")\n' for k, v in ops) +
            '    Env.cur.out.print(s)\n  }\n}\n'
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(raw)),
    "aevixlanguage81002": make_sj('let s = "{a}" + "{D}" + "{b}";', 's = replace(s, "{k}", "{v}");', 'print s;', strip_nl=True),
    "sake81030": make_sj('s = "{a}" + "{D}" + "{b}"', 's = Array.join(String.split(s, "{k}"), "{v}")', 'puts(s)', strip_nl=True),
    "alphang82057": make_sj('package entry\n\ts := "{a}" + "{D}" + "{b}"', '\ts := String.join(String.split(s, "{k}"), "{v}")', '\tIO.print(s)\nend_package', strip_nl=True),
    "apexy85003": make_sj('set s = "{a}" + "{D}" + "{b}"', 'set s = join(split(s, "{k}"), "{v}")', 'print(s)', strip_nl=True),
    "jslt65028": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            "".join(f'replace(' for _ in ops) + f'"{a}" + "{D}" + "{b}"' +
            "".join(f', "{esc_dq(re.escape(k))}", "{esc_re_dq(v)}")' for k, v in ops) + "\n"
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(raw)),
    "fitz79004": make_sj('fn main() -> Int {\n    let s = "{a}" + "{D}" + "{b}"', '    s = s.split("{k}").join("{v}")', '    print(s)\n    return 0\n}', strip_nl=False),
    "ezlanguage79007": make_sj('s = "{a}" + "{D}" + "{b}"', 's = join(split(s, "{k}"), "{v}")', 'print(s)', strip_nl=False),
    "mshell79016": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            f'"{a}" "{D}" + "{b}" +\n' +
            "".join(f'"{esc_dq(k)}" split "{esc_dq(v)}" join\n' for k, v in ops) +
            'wl\n'
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(_strip_lf(raw))),
    "mollang79024": make_sj('let s = "{a}" + "{D}" + "{b}";', 's = s:split("{k}"):join("{v}");', 'process.stdout.write(s);'),
    "spectator79025": make_sj('let s = "{a}" + "{D}" + "{b}"', 's = replace(s, "{k}", "{v}")', 'Trace(s)', strip_nl=True),
    "deemon79046": make_sj('local s = "{a}" + r"{D}" + "{b}";', 's = s.replace("{k}", "{v}");', 'print s,;'),
    "lube81037": make_sj('mut s = "{a}" + "{D}" + "{b}"', 's = s.split("{k}").join("{v}")', 'print(s)', esc=esc_dq_hex, strip_nl=True),
    "jolt82010": make_sj('function main(): void {\n    let s = "{a}" + "{D}" + "{b}";', '    s = s.split("{k}").join("{v}");', '    console.log(s);\n}', strip_nl=True),
    "kir82018": make_sj('s = "{a}" + "{D}" + "{b}"', 's = join(split(s, "{k}"), "{v}")', 'print.s', strip_nl=True),
    "ti82025": _ti_barrier,
    "epsilon77040": make_sj('s = "{a}" + "{D}" + "{b}";', 's = s.replace("{k}", "{v}");', 's.print();'),
    "javagony78047": make_sj('public class Relay {\n    public static void main(String[] args) {\n        String s = "{a}" + "{D}" + "{b}";', '        s = s.replace("{k}", "{v}");', '        System.out.print(s);\n    }\n}'),
    "lollypop81025": make_sj('var s = "{a}" + "{D}" + "{b}"', 's = s.replaceAll("{k}", "{v}")', 's', esc_k=lambda s: esc_dq(re.escape(s))),
    "moshell81025": make_sj('var s = "{a}{D}{b}"', 's = s.split("{k}").join("{v}")', 'printf "%s" $s', esc=esc_dq_bs),
    "caiman83003": make_sj('let s = "{a}" + "{D}" + "{b}"', 'let s = s.split("{k}").join("{v}")', 'print(s)', esc=esc_dq_hex, strip_nl=True),
    "arise89008": make_sj('let s = "{a}" + "{D}" + "{b}";', 's = s.split("{k}").join("{v}");', 'print(s);', strip_nl=True),
    "daimond88047": make_sj('extern fn printf(fmt: string, ...) -> i32\nfn main() {\n    let mut s = "{a}" + "{D}" + "{b}"', '    s = s.replace("{k}", "{v}")', '    unsafe { printf("%s", s) }\n}'),
    "chomski61000": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            'begin { add "' + a + '"; add "' + D + '"; add "' + b + '"; ' +
            "".join(f'replace "{esc_dq(k)}" "{esc_dq(v)}"; ' for k, v in ops) +
            'print; quit; }\n'
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(raw)),
    "oiscript81002": make_sj('s = "{a}" + "{D}" + "{b}"', 's = s.replace("{k}", "{v}")', 'print(s)', esc=esc_re_dq, esc_k=lambda s: esc_dq(re.escape(s)), strip_nl=True),
    "smolt81045": make_sj('let s = "{a}" + "{D}" + "{b}"', 's = s.split("{k}").join("{v}")', 'print(s)', strip_nl=True),
    "pycustomscript82020": make_sj('s = "{a}" + "{D}" + "{b}"', 's = "{v}".join(s.split("{k}"))', 'print(s, end="")'),
    "cskript82012": _cskript_barrier,
    "elle81008": make_sj('use std/prelude;\nfn main() {\n    s := "{a}" + "{D}" + "{b}";', '    s = s.replace("{k}", "{v}");', '    $printf("{}", s);\n}'),
    "vulcan60023": _vulcan_barrier,
    "titanium60006": _titanium_barrier,
    "vbscript66003": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            f's = "{a}" & "{D}" & "{b}"\n' +
            "".join(f's = Replace(s, "{k}", {_vb_expr(v)})\n' for k, v in ops) +
            'WScript.StdOut.Write s\n'
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(raw, "~@#%&=,:;")),
    "directive82013": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            f's = "{a}" & "{D}" & "{b}"\n' +
            "".join(f's = replace(s, "{k}", {_vb_expr(v)})\n' for k, v in ops) +
            'Directive.StdOut.Write s\n'
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(raw, "~@#%&=,:;")),
    "funcgo88003": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            'package main\nimport (\n  "fmt"\n  "clojure/string"\n)\nfunc main(){\nvar s = str("' + a + '", "' + D + '", "' + b + '")\n' +
            "".join(f's = string.replace(s, "{esc_dq(k)}", "{esc_dq(v)}")\n' for k, v in ops) +
            'fmt.Println(s)\n}\n'
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(_strip_lf(raw))),
    "recursor80047": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            f's = "{a}{D}{b}"\n' +
            "".join(f's = s:split("{k}"):join({_recursor_v(v)})\n' for k, v in ops) +
            '@@s\n'
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(raw, "@#%&=,;")),
    "rustmini82028": make_sj('fn main() {\n    let mut s = "{a}" + "{D}" + "{b}";', '    s = s.replace("{k}", "{v}");', '    print!("{}", s);\n}'),
    "yona81059": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            'import print from Std\\Io in\nimport split, join from Std\\String in\n' +
            f'let s0 = "{a}" ++ "{D}" ++ "{b}" in\n' +
            "".join(f'let s{i+1} = join "{esc_dq(v)}" (split "{esc_dq(k)}" s{i}) in\n' for i, (k, v) in enumerate(ops)) +
            f'print s{len(ops)}\n'
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(raw)),
    "gambas66007": make_sj('Dim s As String\ns = "{a}" & "{D}" & "{b}"', 's = Join(Split(s, "{k}"), "{v}")', 'Print s;', strip_nl=False),
    "ipp81042": make_sj('var s = "{a}" + "{D}" + "{b}";', 's = join("{v}", split(s, "{k}"));', 'printf("%s", s);'),
    "stave81051": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            'import std.io;\nfn main() -> i32 {\n    let s = "' + a + '" + "' + D + '" + "' + b + '";\n' +
            "".join(f'    s = "{esc_dq(v)}".join(s.split("{esc_dq(k)}"));\n' for k, v in ops) +
            '    io.print(s);\n    return 0;\n}\n'
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(raw)),
    "vyb81036": make_sj('main() -> {\n    s<Str> = "{a}" + "{D}" + "{b}"', '    s = s.replace("{k}", "{v}")', '    print(s)\n}', strip_nl=False),
    "wxbasic77018": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            'Function Rep(s, k, v)\n'
            '  Dim res = ""\n'
            '  Dim pos = 1\n'
            '  Dim idx = InStr(pos, s, k)\n'
            '  While idx > 0\n'
            '    res = res + Mid(s, pos, idx - pos) + v\n'
            '    pos = idx + Len(k)\n'
            '    idx = InStr(pos, s, k)\n'
            '  Wend\n'
            '  Return res + Mid(s, pos)\n'
            'End Function\n'
            f'Dim s = "{a}" + "{D}" + "{b}"\n' +
            "".join(f's = Rep(s, "{esc_dq(k)}", "{esc_dq(v)}")\n' for k, v in ops) +
            'Print s;\n'
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(raw)),
    "autolang81036": make_sj('var s = "{a}" + "{D}" + "{b}"', 's = s.replace("{k}", "{v}")', 'print(s)', strip_nl=False),
    "siyo81061": make_sj('mut s = "{a}" + "{D}" + "{b}"', 's = replace(s, "{k}", "{v}")', 'print(s)', strip_nl=False),
    "ionic82016": make_sj('mut s = str_concat("{a}", "{D}");\ns = str_concat(s, "{b}");', 's = str_replace(s, "{k}", "{v}");', 'print(s);'),
    "exec77015": make_sj("s = '{a}' + '{D}' + '{b}'", "s = s.replace('{k}', '{v}')", 'print(s)', esc=esc_sq, strip_nl=True),
    "incan79004": make_sj('s = "{a}" + "{D}" + "{b}"', 's = s.replace("{k}", "{v}")', 'print(s, end="")', strip_nl=False),
    "botscript81040": make_ssa('?bs 0.2\nlet s0 = "{a}" + "{D}" + "{b}";', 'let s{i} = s{p}.replaceAll("{k}", "{v}");', 'console.log(s{N});', strip_nl=True),
    "gauntlet81045": make_ssa('package main\nimport "fmt" as fmt\nimport "strings" as strings\nfun main(): Unit {\n  let s0 = "{a}" + "{D}" + "{b}"', '  let s{i} = strings.join(strings.split(s{p}, "{k}"), "{v}")', '  fmt.print(s{N})\n}', strip_nl=False),
    "nevaarize86006": make_sj('import stdlib string as st\ns = "{a}" + "{D}" + "{b}"', 's = st.replace(s, "{k}", "{v}")', 'write(s)'),
    "ject77011": make_sj('let s = "{a}" + "{D}" + "{b}"', 's = s.split("{k}").join("{v}")', 'print s', strip_nl=True),
    "simpler79026": make_expr('"{a}".concat("{D}").concat("{b}")', '{e}.replace("{k}", "{v}")', 'main(sys) {\n  sys.screen.print({e})\n}', strip_nl=True),
    "lizb79045": make_ssa('(global s0 (cat "{a}" "{D}" "{b}"))', '(global s{i} (join (split s{p} "{k}") "{v}"))', '(print s{N})', strip_nl=True),
    "vaja84003": make_ssa('let s0 = String.join("", ["{a}", "{D}", "{b}"])', 'let s{i} = String.join("{v}", String.split("{k}", s{p}))', 'IO.print(s{N})', strip_nl=False),
    "rpscript65014": make_sj('concat "{a}" "{D}" "{b}" | as "s" __', 'replace "{k}" "{v}" $s | as "s" __', 'stdout $s'),
    "little65001": make_sj('void main() {\n  string s = "{a}" + "{D}" + "{b}";', '  s = join("{v}", split("{k}", s));', '  puts(nonl: s);\n}'),
    "sdlbasic77021": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            'Function Rep(s, k, v)\n'
            '  res = ""\n'
            '  pos = 1\n'
            '  idx = instr(pos, s, k)\n'
            '  While idx > 0\n'
            '    res = res + mid$(s, pos, idx - pos) + v\n'
            '    pos = idx + len(k)\n'
            '    idx = instr(pos, s, k)\n'
            '  Wend\n'
            '  Return res + mid$(s, pos)\n'
            'End Function\n'
            f's = "{a}" + "{D}" + "{b}"\n' +
            "".join(f's = Rep(s, "{esc_dq(k)}", "{esc_dq(v)}")\n' for k, v in ops) +
            'print s;\n'
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(raw)),
    "tab75014": make_expr('("{a}" + "{D}" + "{b}")', 'replace({e}, "{k}", "{v}")', '{e}', strip_nl=False),
    "pex82016": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            f'let s (+ (+ "{a}" "{D}") "{b}");\n' +
            "".join(f'let s (replace s /{re.escape(k).replace("/", "\\/")}/g "{esc_re_dq(v)}");\n' for k, v in ops) +
            "s\n"
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(raw, p_choices="~@#%=,:;")),
    "address60066": make_sj('s = concat{"{a}", concat{"{D}", "{b}"}}', 's = replace{s, "{k}", "{v}"}', 'Print{s}', strip_nl=True),
    "vii84017": make_expr('"{a}" + "{D}" + "{b}"', 'replace({e}, "{k}", "{v}")', 'put {e}', strip_nl=False),
    "scriny84046": make_sj('s = "{a}" + "{D}" + "{b}";', 's = replace(s, "{k}", "{v}");', 'print(s);', strip_nl=True),
    "uad87043": make_ssa('fn main() {\n    let s0 = "{a}" + "{D}" + "{b}";', '    let s{i} = replace(s{p}, "{k}", "{v}");', '    println(s{N});\n}', strip_nl=True),
    "scargox88006": make_sj('let s = "{a}" + "{D}" + "{b}"', 'set s to replace(s, "{k}", "{v}")', 'write(s)', strip_nl=False),
    "gojo88041": make_ssa('fn main() {\n    let s0 = "{a}" + "{D}" + "{b}"', '    let s{i} = s{p}.replace("{k}", "{v}")', '    print(s{N})\n}', strip_nl=False),
    "quantum89021": make_sj('s = "{a}" + "{D}" + "{b}";', 's = s.replace("{k}", "{v}");', 'printf("%s", s);', strip_nl=False),
    "legible89046": make_expr('"{a}" + "{D}" + "{b}"', 'replace({e}, "{k}", "{v}")', 'function main(): nothing\n  intent: emit payload table\n  print({e})\nend', strip_nl=True),
    "kronyn90063": make_sj('set s "{a}{D}{b}"', 'set s [replace $s "{k}" "{v}"]', 'write $s', strip_nl=False),
    "phelt84042": make_sj('let st = module("string");\nlet s = "{a}" + "{D}" + "{b}";', 's = st.replace(s, "{k}", "{v}");', 'print(s);', strip_nl=False),
    "ally84049": make_ssa('import sys as {console}\nvar s0 = "{a}" + "{D}" + "{b}"', 'var s{i} = str.replaceAll(s{p}, "{k}", "{v}")', 'console.write(s{N})', strip_nl=False),
    "dillrex85018": make_sj('fn main then\n    set s = "{a}" + "{D}" + "{b}"', '    set s = replace(s, "{k}", "{v}")', '    print(s)\nend\nmain()', strip_nl=True),
    "neplang85060": make_sj('import io\ns = "{a}" + "{D}" + "{b}"', 's = s.replace("{k}", "{v}")', 'io.write(s)', strip_nl=False),
    "patina88056": make_ssa('fn main() {\n    var s0 = "{a}" + "{D}" + "{b}"', '    var s{i} = replace(s{p}, "{k}", "{v}")', '    print(s{N})\n}', strip_nl=False),
    "snip88039": make_sj('import "io";\nimport "string";\nlet s = "{a}" + "{D}" + "{b}";', 's = string.replace(s, "{k}", "{v}");', 'io.print(s);', strip_nl=False),
    "kwenda90013": make_expr('"{a}" + "{D}" + "{b}"', 'badilisha({e}, "{k}", "{v}")', 'kazi kuu() {\n    andika({e})\n}', strip_nl=True),
    "tuxlang84034": make_sj('import text\nlocal s = "{a}" + "{D}" + "{b}"', 's = text.replace(s, "{k}", "{v}")', 'print(s)', strip_nl=True),
    "yona81059": make_ssa(
        'import print from Std\\Io in\nimport split, join from Std\\String in\nlet s0 = "{a}" + "{D}" + "{b}" in',
        'let s{i} = join "{v}" (split "{k}" s{p}) in',
        'print s{N}',
        strip_nl=False,
    ),
    "piskra91035": make_sj('s = "{a}" + "{D}" + "{b}"', 's = replace(s, "{k}", "{v}")', 'print(s)', esc=esc_dq_hex, strip_nl=True),
    "porta91036": make_ssa('let s0 = "{a}" + "{D}" + "{b}"', 'let s{i} = replace(s{p}, "{k}", "{v}")', 'print(s{N})', strip_nl=False),
    "femboy91039": make_sj('insert_into s = "{a}" + "{D}" + "{b}";', 's = replace(s, "{k}", "{v}");', 'moan(s);', strip_nl=True),
    "cab92042": make_sj('s = "{a}" + "{D}" + "{b}"', 's = replace(s, "{k}", "{v}")', 'show(s)', strip_nl=True),
    "cirno85061": make_sj('s = "{a}" + "{D}" + "{b}"', 's["{k}"] = "{v}"', 'print(s, "")', strip_nl=False),
    "corros88046": make_sj('s = "{a}" + "{D}" + "{b}"', 's = s.reforge("{k}", "{v}")', 'speak(s)', strip_nl=True),
    "cyva87045": make_sj('string s = "{a}" + "{D}" + "{b}"', 's = s.Replace("{k}", "{v}")', 'Print(s)', strip_nl=True),
    "dialect85042": make_sj('set s to "{a}" + "{D}" + "{b}"', 'set s to replace(s, "{k}", "{v}")', 'say s', esc=esc_dq_hex, strip_nl=True),
    "funxy84026": make_sj('s = "{a}" + "{D}" + "{b}"', 's = replace(s, "{k}", "{v}")', 'print(s)', strip_nl=True),
    "hamar92061": make_sj('s = "{a}" _ "{D}" _ "{b}"', 's = s.replace("{k}", "{v}")', 'olika s', strip_nl=True),
    "josson85009": make_expr("'{a}{D}{b}'", "{e}.replace('{k}','{v}')", "{e}", esc=esc_sq, strip_nl=False),
    "judoscript69011": make_sj('s = "{a}" + "{D}" + "{b}";', 's = s.replace("{k}", "{v}");', 'print s;', strip_nl=False),
    "kestrel82017": make_sj('fun main() {\n    var s = "{a}" + "{D}" + "{b}"', '    s = replace(s, "{k}", "{v}")', '    say(s)\n}', strip_nl=True),
    "labscript82002": make_sj('sample s = "{a}" + "{D}" + "{b}";', 's = replace(s, "{k}", "{v}");', 'report s;', strip_nl=True),
    "larz89021": make_sj('let s = "{a}" + "{D}" + "{b}"', 's = s.replace("{k}", "{v}")', 'print(s)', strip_nl=True),
    "panalang82063": make_sj('var s = "{a}" + "{D}" + "{b}";', 's = s.reemplazar("{k}", "{v}");', 'imprimir(s);', strip_nl=True),
    "saw91030": make_sj('func main() {\n    var s = "{a}" + "{D}" + "{b}"', '    s = s.replace("{k}", "{v}")', '    print(s)\n}', esc=esc_dq_hex, strip_nl=True),
    "stealth91031": make_sj('main:\n\ts = "{a}" + "{D}" + "{b}"', '\ts = s.replace("{k}", "{v}")', '\tprint s', strip_nl=True),
    "vitalis81052": make_sj('fn main() {\n    let mut s = "{a}" + "{D}" + "{b}";', '    s = s.replace("{k}", "{v}");', '    println(s);\n}', strip_nl=True),
    "voltz82029": make_sj('let s = "{a}" + "{D}" + "{b}";', 's = s.replace("{k}", "{v}");', 'print(s);', strip_nl=True),
    "winbatch69001": make_sj('s = StrCat("{a}", "{D}", "{b}")', 's = StrReplace(s, "{k}", "{v}")', 'WriteStdout(s)', strip_nl=False),
    "zcythe87031": make_sj('s: str = "{a}" + "{D}" + "{b}"', 's = @str::repall(s, "{k}", "{v}")', '@cout << s', strip_nl=False),
    "bscript84001": make_sj('def main() {\n  s := "{a}" + "{D}" + "{b}";', '  s = replace(s, "{k}", "{v}");', '  print(s);\n}', strip_nl=True),
    "scriban84000": make_expr('"{a}" + "{D}" + "{b}"', '({e} | string.replace "{k}" "{v}")', '{{ {e} -}}', strip_nl=False),
    "caria82044": make_sj('rune main() -> int {\n    s := "{a}" + "{D}" + "{b}"', '    s := replace(s, "{k}", "{v}")', '    say(s)\n    ret 0\n}', strip_nl=True),
    "loxic92013": make_sj('let mut s = "{a}" + "{D}" + "{b}";', 's = replace(s, "{k}", "{v}");', 'println(s);', strip_nl=True),
    "slew84015": make_sj('s := "{a}" + "{D}" + "{b}";', 's = string.Replace(s, "{k}", "{v}");', 'console.Print(s);', strip_nl=False),
    "yarara92010": make_sj('s = "{a}" + "{D}" + "{b}"', 'myengovia(s, "{k}", "{v}")', "he'i s", strip_nl=True),
    "ddgpw82016": make_sj('texto s = "{a}" + "{D}" + "{b}";', 's = substituir(s, "{k}", "{v}");', 'imprimir(s);', strip_nl=True),
    "miniflow91062": make_sj('s = "{a}" + "{D}" + "{b}"', 's = str.replace(s, "{k}", "{v}")', 'print(s)', strip_nl=True),
    "nicholas82036": make_sj('s = "{a}" + "{D}" + "{b}"', 's = replace:s,"{k}","{v}"', 'println:s', esc=esc_dq_bs, strip_nl=True),
    "bangla92055": make_sj('bishwo s = "{a}" + "{D}" + "{b}";', 's = bodlo(s, "{k}", "{v}");', 'dekho(s);', strip_nl=True),
    "lovax82029": make_sj('use strings\nset s = "{a}" + "{D}" + "{b}"', 's = strings.replace(s, "{k}", "{v}")', 'say s', esc=esc_dq_bs, strip_nl=True),
    "luna85058": make_sj('-> s "{a}" + "{D}" + "{b}"', '-> s replace(s, "{k}", "{v}")', 'print(s)', strip_nl=True),
    "mca82032": make_sj("const string = import('string')\ns = '{a}' + '{D}' + '{b}'", "s = string.replace(s, '{k}', '{v}')", "print(s)", esc=esc_sq, strip_nl=False),
    "isay90017": make_expr('std.in("{a}" + "{D}" + "{b}")', '{e}\n  .string.replace("{k}", "{v}")', '{e}\n  .std.out()', strip_nl=False),
    "huaben91006": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            'import \'std/string\' as st\ndef main = ' +
            "".join(f'st.replace %%%%%"{k}"%%%%% %%%%%"{v}"%%%%% (' for k, v in reversed(ops)) +
            f'%%%%%"{a}"%%%%% ++ %%%%%"{D}"%%%%% ++ %%%%%"{b}"%%%%%' +
            ')' * len(ops) + '\n'
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(raw, p_choices="~#%&=,:;")),
    "tress91044": make_sj('source "std_string.trs" as st\nlet s = "{a}" + "{D}" + "{b}"', 's = st.repl(s, "{k}", "{v}")', 'disp(s)', strip_nl=True),
    "rtfl92005": make_sj('def s = concat("{a}", concat("{D}", "{b}"))', 's = string_replace(s, "{k}", "{v}")', 'println(s)', esc=lambda s: s.replace("\\", "\\\\").replace('"', '\\"'), strip_nl=True),
    "nadra82056": make_sj('s = "{a}" + "{D}" + "{b}"', 's = s.replace("{k}", "{v}")', 'print(s)', strip_nl=True),
    "pycustomscript82020": make_sj('s = "{a}" + "{D}" + "{b}"', 's = s.replace("{k}", "{v}")', 'print(s, end="")', strip_nl=False),
    "seq77024": make_sj('s = "{a}" + "{D}" + "{b}"', 's = s.replace("{k}", "{v}")', "print(s, end='')", strip_nl=False),
    "qooookalan80049": make_sj('s = "{a}" + "{D}" + "{b}"', 's = s.replace("{k}", "{v}")', 'out s, end=""', strip_nl=False),
    "adam81024": make_sj('s = "{a}" + "{D}" + "{b}"', 's = s.replace("{k}", "{v}")', 'print(s)', strip_nl=True),
    "tigr82015": make_sj('s = "{a}" + "{D}" + "{b}"', 's = s.replace("{k}", "{v}")', 'print(s)', strip_nl=True),
    "tg84044": make_sj('var s = "{a}" + "{D}" + "{b}";', 's = s.replace("{k}", "{v}");', 'print(s, end="");', strip_nl=False),
    "oren82056": make_sj('var s = "{a}" + "{D}" + "{b}"', 's = s.replace("{k}", "{v}")', 'print(s)', strip_nl=True),
    "liturgy82002": make_sj('s = "{a}" + "{D}" + "{b}"', 's = s.replace("{k}", "{v}")', 'print(s)', strip_nl=True),
    "nc84027": make_sj('s = "{a}" + "{D}" + "{b}"', 's = s.replace("{k}", "{v}")', 'print(s)', strip_nl=True),
    "vora82030": make_sj('let s = "{a}" + "{D}" + "{b}"', 's = s.replaceAll("{k}", "{v}")', 'print(s)', strip_nl=True),
    "novajs82057": make_sj('let s = "{a}" + "{D}" + "{b}"', 's = s.split("{k}").join("{v}")', 'print(s)', strip_nl=True),
    "sabaka84037": make_sj('var s = "{a}" + "{D}" + "{b}";', 's = s.split("{k}").join("{v}");', 'print(s);', strip_nl=True),
    "quarz84044": make_sj('s = "{a}" + "{D}" + "{b}"', 's = s.split("{k}").join("{v}")', 'print(s)', strip_nl=False),
    "cicekliscript88015": make_sj('s = "{a}" + "{D}" + "{b}";', 's = s.split("{k}").join("{v}");', 'cicekli.print(s);', strip_nl=False),
    "rasfix93007": make_sj('s = "{a}" :: "{D}" :: "{b}"', 's = s.replace("{k}", "{v}")', 'Console.Print(s)'),
    "bishop93063": make_expr('("{a}" + "{D}" + "{b}")', '{e}.replace_all("{k}", "{v}")', 'fn main() {\n    print({e});\n}', strip_nl=True),
    "ved94004": make_ssa('let s0 = "{a}" + "{D}" + "{b}"', 'let s{i} = replace(s{p}, "{k}", "{v}")', 'print s{N}', esc=lambda s: esc_dq(s).replace("{", "\\{")),
    "vibe94022": make_sj('let s = "{a}" + "{D}" + "{b}";', 's = s.split("{k}").join("{v}");', 'print(s);', strip_nl=True),
    "lizard82026": make_sj('s = "{a}" + "{D}" + "{b}"', 's = join(split(s, "{k}"), "{v}")', 'say s', strip_nl=True),
    "grenat90030": make_sj('def main\n  s = "{a}" + "{D}" + "{b}"', '  s = s.split("{k}").join("{v}")', '  puts s\nend', strip_nl=True),
    "flitz87002": make_sj('s = "{a}" + "{D}" + "{b}"', 's = "{v}".join(s.split("{k}"))', 'print(s, end="")'),
    "zenpp85059": make_sj('s = "{a}" + "{D}" + "{b}"', 's = join(split(s, "{k}"), "{v}")', 'print(s)'),
    "tinox91052": make_sj('class Main {\n    fnc main() -> Int32 {\n        var s = "{a}" + "{D}" + "{b}"', '        s = s.split("{k}").join("{v}")', '        print(s)\n        return 0\n    }\n}'),
    "skarlett82018": make_sj("s = '{a}' + '{D}' + '{b}'", "s = join(split(s, '{k}'), '{v}')", "stdout(s)", esc=esc_sq),
    "porta91036": make_ssa('let mut s0 = "{a}" + "{D}" + "{b}"', 'let s{i} = replace(s{p}, "{k}", "{v}")', 'print(s{N})', esc=lambda s: s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\t", "\\t").replace("{", "\\{"), strip_nl=False),
    "c592041": make_sj('#namespaces 0;\ninclude <std.c5h>\nvoid main() {\n    string s = "{a}" + "{D}" + "{b}";', '    s = s.replace("{k}", "{v}");', '    printf("%s", s);\n}', strip_nl=False),
    "pyr393009": make_sj('#import "string";\nmain :: () {\n    s := "{a}" + "{D}" + "{b}";', '    s = replace(s, "{k}", "{v}");', '    print(s);\n}', strip_nl=False),
    "yah88042": make_sj('s is "{a}" + "{D}" + "{b}"', 's is s.split("{k}").join("{v}")', 'print s', esc=lambda s: esc_dq(s).replace("(", "\\("), strip_nl=True),
    "jspython83004": make_sj('s = """{a}{D}{b}"""', 's = s.split("""{k}""").join("""{v}""")', 'print(s)', esc=lambda s: s.replace("\\", "\\\\").replace('"', '\\"'), strip_nl=True),
    "jdx92014": lambda raw: (lambda p, body, toks: (
        (lambda ops, a, b:
            'import { Replace } from "jdx:regex";\n'
            f'let s = "{esc_dq(a)}" + "{D}" + "{esc_dq(b)}";\n' +
            "".join(f's = Replace("{esc_dq(re.escape(k))}", s, "{esc_dq(v.replace(chr(92), chr(92)*2))}");\n' for k, v in ops) +
            'System.Output(s);\n'
        )(chained_ops(p, toks), *body.split(D))
    ))(*encode_collapse(_strip_lf(raw))),
}

ANCHORS = [
    "quimera82001",
    "shortc77015",
    "pl1160006",
    "spk60014",
    "iitran60006",
    "ivpy87003",
    "nilscript77052",
    "assemblyscript64022",
    "huwcode77000",
    "zkl77003",
    "dragon77000",
    "owenlang77000",
    "taichi77003",
    "conflate77019",
    "snakemake77022",
    "kode77014",
    "ansibasic77009",
    "basic097700",
    "litan79036",
    "checklang79018",
    "optic82040",
    "bhl79062",
    "gfabasic77011",
    "fakelua79023",
    "grimoire79023",
    "observable65012",
    "bython64024",
    "qooookalan80049",
    "objj65025",
    "ometa66025",
    "pegjs64025",
    "mcscript81021",
    "ubasic77063",
    "wala81053",
    "codi82001",
    "nimble79044",
    "kenga82001",
    "ezlanguage79007",
    "wxbasic77018",
    "msxbasic77007",
    "b65023",
    "futurebasic77001",
    "smallc60005",
    "plm60006",
    "plp60007",
    "forth5160047",
    "boil60062",
    "titanium60006",
    "vulcan60023",
    "bread84016",
    "seq77024",
    "pycustomscript82020",
    "tg84044",
    "glimmerjs66016",
    "blackcoffee77007",
    "creativebasic77002",
    "dragonbasic64016",
    "luau77024",
    "actionscript65031",
    "vaxbasic66016",
    "mallardbasic66016",
    "zeek65019",
    "sis79023",
]

def _esc_patina(s):
    return esc_dq(s).replace("{", "\\x7b").replace("}", "\\x7d")


def _esc_sikhar(s):
    return esc_dq(s).replace("{", "\\{")


def _make_lbd_barrier():
    def fn(raw):
        p, body, toks = encode_collapse(raw)
        ops = chained_ops(p, toks)
        a, b = body.split(D)
        parts = [f'let s0 = "{esc_dq(a)}{D}{esc_dq(b)}" in']
        for i, (k, v) in enumerate(ops, 1):
            parts.append(f'let s{i} = (join "{esc_dq(v)}" (split "{esc_dq(k)}" s{i-1})) in')
        parts.append(f'(print s{len(ops)})')
        return "\n".join(parts)
    fn.strip_nl = False
    return fn


def _make_saytring_barrier():
    def fn(raw):
        raw = _strip_lf(raw)
        p, body, toks = encode_collapse(raw)
        ops = chained_ops(p, toks)
        a, b = body.split(D)
        lines = ['define obj as ("")', 'obj has [s]', f'set obj\'s s as ("{esc_dq(a)}" + "{D}" + "{esc_dq(b)}";)']
        for k, v in ops:
            lines.append(f'obj\'s s do replace using ["{esc_dq(k)}", "{esc_dq(v)}"] on obj\'s s')
        lines.append('say(obj\'s s)')
        return "\n".join(lines)
    fn.strip_nl = True
    return fn


BARRIERS["patina88056"] = make_sj(
    'use std.io\nfn main() {\n    mut s = "{a}" + "{D}" + "{b}"',
    '    s = replace(s, "{k}", "{v}")',
    '    print(s)\n}',
    esc=_esc_patina, strip_nl=False,
)
BARRIERS["laping82004"] = make_sj(
    's = "{a}" + "{D}" + "{b}"',
    's = join(split(s, "{k}"), "{v}")',
    'print(s)',
    esc=esc_dq_bs, strip_nl=True,
)
BARRIERS["gaz84024"] = make_sj(
    '$s = "{a}" .. "{D}" .. "{b}";',
    '$s = join(split($s, "{k}"), "{v}");',
    'echo $s;',
    esc=esc_dq_hex, strip_nl=True,
)
BARRIERS["ball82039"] = make_ssa(
    'let s0 = "{a}" ++ "{D}" ++ "{b}" in',
    'let s{i} = join("{v}", split("{k}", s{p})) in',
    'let _ = io_stdout(1, s{N}) in io_set_exit(0)',
    strip_nl=False,
)
BARRIERS["sikhar89003"] = make_sj(
    'aayaat std.text\nrakha s = "{a}" + "{D}" + "{b}"',
    'rakha s = text.join("{v}", text.split(s, "{k}"))',
    'dekha s',
    esc=_esc_sikhar, strip_nl=True,
)
BARRIERS["lbd84026"] = _make_lbd_barrier()
BARRIERS["saytring88055"] = _make_saytring_barrier()


def _make_cardamom_barrier():
    def fn(raw):
        raw = _strip_lf(raw)
        p, body, toks = encode_collapse(raw)
        ops = chained_ops(p, toks)
        N = len(ops)
        def sub_toks(s, start_pos):
            s = s.replace("$", "$1")
            for pos in range(start_pos, N):
                k = ops[pos][0]
                idx = N + 1 - pos
                if k in s:
                    s = s.replace(k, f"${idx}")
            return s
        tmpl = sub_toks(body, 0)
        vals = ["$"] + [sub_toks(ops[N - 1 - j][1], N - j) for j in range(N)]
        a, b = tmpl.split(D)
        arg_str = ", ".join(f'"{esc_dq(x)}"' for x in vals)
        return f'import io;\nfn main() {{\n  io.println("{esc_dq(a)}" + "{D}" + "{esc_dq(b)}", {arg_str});\n}}\n'
    fn.strip_nl = True
    return fn


def _make_vyrn_barrier():
    def fn(raw):
        p, body, toks = encode_collapse(raw)
        ops = chained_ops(p, toks)
        a, b = body.split(D)
        lines = [
            "def rep(s: string, k: string, v: string) -> string",
            "  let out = {}",
            "  let i: number = 1",
            "  let kl: number = string.len(k)",
            "  while true do",
            "    let a = string.find(s, k, i)",
            "    if a == nil then break end",
            "    if a > i then table.insert(out, string.sub(s, i, a - 1)) end",
            "    table.insert(out, v)",
            "    i = a + kl",
            "  end",
            "  if i <= string.len(s) then table.insert(out, string.sub(s, i)) end",
            "  return table.concat(out)",
            "end",
            f"let s: string = '{esc_sq(a)}' .. '{D}' .. '{esc_sq(b)}'",
        ]
        for k, v in ops:
            lines.append(f"s = rep(s, '{esc_sq(k)}', '{esc_sq(v)}')")
        lines.append("io.write(s)")
        return "\n".join(lines) + "\n"
    fn.strip_nl = False
    return fn


def _make_norma_barrier():
    def fn(raw):
        raw = _strip_lf(raw)
        p, body, toks = encode_collapse(raw)
        ops = chained_ops(p, toks)
        a, b = body.split(D)
        esc_n = lambda s: esc_dq(s).replace("$", "\\$")
        lines = [
            "def rep: s, k, v {",
            '  var out = ""',
            "  var rem = s",
            "  var kl = length(k)",
            "  var idx = indexOf(rem, k)",
            "  while idx >= 0 {",
            "    if idx > 0 { out = concat(out, substring(rem, 0, idx)) }",
            "    out = concat(out, v)",
            "    rem = substring(rem, idx + kl, length(rem) - idx - kl)",
            "    idx = indexOf(rem, k)",
            "  }",
            "  return concat(out, rem)",
            "}",
            f'var s = concat("{esc_n(a)}", concat("{D}", "{esc_n(b)}"))',
        ]
        for k, v in ops:
            lines.append(f's = rep(s, "{esc_n(k)}", "{esc_n(v)}")')
        lines.append("print s")
        return "\n".join(lines) + "\n"
    fn.strip_nl = True
    return fn


def _make_hayashi_barrier():
    def fn(raw):
        p, body, toks = encode_collapse(raw)
        ops = chained_ops(p, toks)
        a, b = body.split(D)
        lines = [f'let s = "{esc_dq(a)}" + "{D}" + "{esc_dq(b)}"']
        for k, v in ops:
            kp = esc_dq(re.escape(k))
            vp = esc_dq(v.replace("\\", "\\\\"))
            lines.append(f's = regexra(s, "{kp}", "{vp}")')
        lines.append('print(s, end="")')
        return "\n".join(lines) + "\n"
    fn.strip_nl = False
    return fn


BARRIERS["cardamom92043"] = _make_cardamom_barrier()
BARRIERS["elle81008"] = make_sj(
    'use std/prelude;\nfn main() {\n    s := "{a}" + "{D}" + "{b}";',
    '    s = s.replace("{k}", "{v}");',
    '    $printf("{}", s);\n}',
    strip_nl=False,
)
BARRIERS["rustmini82028"] = make_sj(
    'fn main() {\n    let mut s = "{a}" + "{D}" + "{b}";',
    '    s = s.replace("{k}", "{v}");',
    '    print!("{}", s);\n}',
    strip_nl=False,
)
BARRIERS["hayashi91024"] = _make_hayashi_barrier()
BARRIERS["steav281051"] = make_sj(
    'bongSlanhOun 0;\nakthe s = "{a}" + "{D}" + "{b}";',
    's = s.replace("{k}", "{v}");',
    'jongyeytha s;',
    strip_nl=True,
)
BARRIERS["excession88051"] = make_sj(
    'var s = "{a}" + "{D}" + "{b}"',
    's = s.replace("{k}", "{v}")',
    'print s',
    esc=_esc_patina, strip_nl=True,
)
BARRIERS["lynxer82031"] = make_sj(
    'fn main() {\n    str s = "{a}" + "{D}" + "{b}";',
    '    s = s.replace("{k}", "{v}");',
    '    println(s);\n}',
    strip_nl=True,
)


def _make_calcmlir_barrier():
    def fn(raw):
        p, body, toks = encode_collapse(raw, p_choices="~@#%&=,:;")
        ops = chained_ops(p, toks)
        a, b = body.split(D)
        lines = [f'let s = ("{esc_dq(a)}" + "{D}" + "{esc_dq(b)}") in']
        for k, v in ops:
            lines.append(f'let s = (join "{esc_dq(v)}" (split "{esc_dq(k)}" s)) in')
        lines.append("print s")
        return "\n".join(lines) + "\n"
    fn.strip_nl = False
    return fn


BARRIERS["geblang81016"] = make_sj(
    'import io;\nvar s = "{a}" + "{D}" + "{b}";',
    's = s.replace("{k}", "{v}");',
    'io.println(s);',
    strip_nl=True,
)
BARRIERS["flylang82039"] = make_sj(
    's: "{a}" + "{D}" + "{b}"',
    's: s.replace("{k}", "{v}")',
    'std.out(s)',
    strip_nl=True,
)
BARRIERS["omglang82039"] = make_sj(
    ';;;omg\nalloc s := "{a}" + "{D}" + "{b}"',
    's := s.replace("{k}", "{v}")',
    'emit s',
    strip_nl=True,
)
BARRIERS["hobbyscript81051"] = make_sj(
    'var s = "{a}" + "{D}" + "{b}";',
    's = s.replace("{k}", "{v}");',
    'io:print(s);',
)
BARRIERS["calcmlir82011"] = _make_calcmlir_barrier()
BARRIERS["raytask82011"] = make_sj(
    'import bstd.io;\nvoid Main() {\n  var s = "{a}" + "{D}" + "{b}";',
    '  s = s.replace("{k}", "{v}");',
    '  print(s);\n}',
    strip_nl=True,
)
BARRIERS["pycp87035"] = make_sj(
    'import io\nlet s = "{a}" + "{D}" + "{b}"',
    's = s.replace("{k}", "{v}")',
    'io.print(s)',
    strip_nl=True,
)
BARRIERS["mitoy82039"] = make_sj(
    'fn Main() {\n  s = "{a}" + "{D}" + "{b}";',
    '  s = s.replace("{k}", "{v}");',
    '  Trace(s);\n}',
)
BARRIERS["iexxu83006"] = make_sj(
    's = "{a}" + "{D}" + "{b}"',
    's = s.replace("{k}", "{v}")',
    'print(s)',
    strip_nl=True,
)
BARRIERS["educode82031"] = make_sj(
    'program P\n  method main()\n    string s = "{a}" + "{D}" + "{b}"',
    '    s = s.replace("{k}", "{v}")',
    '    robot.say(s)\n  end method\nend program',
    strip_nl=True,
)
BARRIERS["adam81024"] = make_sj(
    's = "{a}" + "{D}" + "{b}"',
    's = s.replace("{k}", "{v}")',
    'print(s)',
    strip_nl=True,
)
BARRIERS["djinn81051"] = make_sj(
    'import std::sys;\ni32 main() {\n    mut str s = "{a}" + "{D}" + "{b}";',
    '    s = s.replace("{k}", "{v}");',
    '    Console.printf("%s", s);\n    return 0;\n}',
)


for _bad_bid in (
    "kir82018",
    "titanium60006", "vulcan60023", "qooookalan80049", "seq77024", "pycustomscript82020",
    "tg84044",
    "wxbasic77018", "fakelua79023", "ezlanguage79007",
):
    BARRIERS.pop(_bad_bid, None)

_HEX_ALPHA = "0123456789abcdefX"


def make_hom_bridge(bname, pref="", cmap=None, suf=""):
    bar = BARRIERS[bname]
    vals = {name: cell.cell_contents for name, cell in zip(bar.__code__.co_freevars, bar.__closure__)}
    init_s, step_s, out_s = vals["init_s"], vals["step_s"], vals["out_s"]
    esc, ek, strip_nl = vals["esc"], vals["ek"], vals["strip_nl"]
    p_choices, escape_tab = vals["p_choices"], vals["escape_tab"]

    if cmap is None:
        d_ops = []
    else:
        used = set(_HEX_ALPHA) | set("".join(cmap.values()))
        sep = next(c for c in "~@#%&=,:;!^$?|-+*/<>[]{}()_" if c not in used)
        tags = list("ghijklmnopqrstuvw")
        d_ops = [(c, sep + t) for c, t in zip(_HEX_ALPHA, tags)]
        d_ops += [(sep + t, cmap[c]) for c, t in zip(_HEX_ALPHA, tags)]

    init_lines = init_s.splitlines()
    idx_assign = next(i for i, l in enumerate(init_lines) if "{a}" in l)
    hdr_lines = init_lines[:idx_assign]
    assign_line = init_lines[idx_assign]
    out_lines = out_s.splitlines()
    vname = "$s" if "$s" in step_s else "s"

    def sub_v(txt, nv):
        return txt.replace("$s", nv) if vname == "$s" else re.sub(r"\bs\b", nv, txt)

    def fn(raw):
        if strip_nl and not raw.endswith("\n"):
            raise ValueError(f"strip_nl mismatch on {bname}")
        r = raw[:-1] if strip_nl else raw
        a0, b0 = r.split(D)
        a_in = a0 + pref
        b_in = suf + b0
        pa, body_a, toks_a = encode_collapse(a_in + D, p_choices, escape_tab)
        ops_a = chained_ops(pa, toks_a)
        a_part = body_a.split(D)[0]
        pb, body_b, toks_b = encode_collapse(D + b_in, p_choices, escape_tab)
        ops_b = chained_ops(pb, toks_b)
        b_part = body_b.split(D)[1]

        def emit_block(v, val_expr, ops):
            al = sub_v(assign_line, v).replace("{a}", val_expr).replace("{D}", "").replace("{b}", "")
            st_tpl = sub_v(step_s, v)
            lines = [al]
            for k, val in ops:
                lines.append(st_tpl.replace("{k}", ek(k)).replace("{v}", esc(val)))
            return lines

        va, vd, vb = (vname + "a", vname + "d", vname + "b") if vname != "$s" else ("$sa", "$sd", "$sb")
        if not strip_nl:
            lines = list(hdr_lines)
            lines.extend(emit_block(va, a_part, ops_a))
            lines.extend([sub_v(l, va) for l in out_lines[:1]])
            lines.extend(emit_block(vd, D, d_ops))
            lines.extend([sub_v(l, vd) for l in out_lines[:1]])
            lines.extend(emit_block(vb, b_part, ops_b))
            lines.extend([sub_v(l, vb) for l in out_lines])
            return "\n".join(lines) + "\n"
        lines = list(hdr_lines)
        lines.extend(emit_block(va, a_part, ops_a))
        lines.extend(emit_block(vd, D, d_ops))
        lines.extend(emit_block(vb, b_part, ops_b))
        concat_expr = f"({va} + {vd} + {vb})"
        for i, ol in enumerate(out_lines):
            if vname in ol:
                lines.append(sub_v(ol, concat_expr))
                lines.extend(out_lines[i + 1:])
                break
        return "\n".join(lines) + "\n"

    return fn


def make_hexafunge_bridge(bname="arise89008"):
    bar = BARRIERS[bname]
    vals = {name: cell.cell_contents for name, cell in zip(bar.__code__.co_freevars, bar.__closure__)}
    esc, ek, p_choices, escape_tab = vals["esc"], vals["ek"], vals["p_choices"], vals["escape_tab"]

    def fn(raw):
        r = raw[:-1] if raw.endswith("\n") else raw
        a0, b0 = r.split(D)
        pa, body_a, toks_a = encode_collapse(a0 + D, p_choices, escape_tab)
        ops_a = chained_ops(pa, toks_a)
        a_part = body_a.split(D)[0]
        pb, body_b, toks_b = encode_collapse(D + b0, p_choices, escape_tab)
        ops_b = chained_ops(pb, toks_b)
        b_part = body_b.split(D)[1]
        lines = [f'let sa = "{a_part}";']
        lines.extend(f'sa = sa.split("{ek(k)}").join("{esc(v)}");' for k, v in ops_a)
        lines.append(f'let sb = "{b_part}";')
        lines.extend(f'sb = sb.split("{ek(k)}").join("{esc(v)}");' for k, v in ops_b)
        lines.append(f'let sd = "{D}";')
        lines.append("let chunks = []; let i = 0; let n = sd.length;")
        lines.append('while (i < n) { let j = i + 8192; if (j > n) { j = n; } chunks.push("\\" " + sd.slice(i, j).split("").reverse().join(" ") + " \\" P"); i = j; }')
        lines.append('print(sa + chunks.join(" ") + sb);')
        return "\n".join(lines) + "\n"

    return fn


def _bf_table_spec(bases, suf=""):
    pref = "".join(("+" * b + (">" if i < len(bases) - 1 else "")) for i, b in enumerate(bases)) + "<" * (len(bases) - 1)
    cmap = {}
    for c in _HEX_ALPHA:
        o = ord(c)
        best_j = min(range(len(bases)), key=lambda j: 2 * j + 2 * abs(o - bases[j]))
        d = o - bases[best_j]
        up = "+" * d if d >= 0 else "-" * (-d)
        dn = "-" * d if d >= 0 else "+" * (-d)
        cmap[c] = ">" * best_j + up + "." + dn + "<" * best_j
    return pref, cmap, suf


def hom_bridge_spec(k0, java_table_fn):
    if k0 == "izeva80059":
        import exp80059c
        return "", {c: exp80059c._FROM0[ord(c)] for c in _HEX_ALPHA}, ""
    if k0 == "folat80052":
        return "", {c: f"out {c}-- ---\n" for c in _HEX_ALPHA}, ""
    if k0 == "freelanguage80002":
        return "", {c: f"+{ord(c)}+outc+{-ord(c)}+" for c in _HEX_ALPHA}, ""
    if k0 == "tooth69025":
        return "", {c: "+" * ord(c) + ". [-]" if False else "+" * ord(c) + ".[-]" for c in _HEX_ALPHA}, ""
    if k0 == "trainfuck82038":
        tf_pref = "".join(f"+{ord(c)}" + (">" if i < len(_HEX_ALPHA) - 1 else "") for i, c in enumerate(_HEX_ALPHA)) + f"<{len(_HEX_ALPHA) - 1}"
        tf_cmap = {c: ("." if i == 0 else f">{i}.<{i}") for i, c in enumerate(_HEX_ALPHA)}
        return tf_pref, tf_cmap, ""
    if k0 == "pada80029":
        import exp80029a
        dp, dsw, bl, rsw = exp80029a._DIST_PATH, exp80029a._DIST_SW, exp80029a._BIT_LIST, exp80029a._RESET_SW
        def _pada_ch(c):
            b, sw, out = ord(c), 0, []
            for bit in bl[b]:
                idx = sw * 8 + bit
                out.append(dp[idx] + "~")
                sw = dsw[idx]
            out.append(dp[sw * 8] + "w")
            sw = dsw[sw * 8]
            for bit in bl[b]:
                idx = sw * 8 + bit
                out.append(dp[idx] + "~")
                sw = dsw[idx]
            if sw:
                out.append(rsw[sw])
            return "".join(out)
        return "", {c: _pada_ch(c) for c in _HEX_ALPHA}, ""
    if k0 == "turtlebf80002":
        return _bf_table_spec([50, 55, 88, 99], suf=">" * 4)
    if k0 == "bfmachine80038":
        return _bf_table_spec([50, 55, 88, 99], suf="")
    if k0 == "bfjumpfirst80046":
        return _bf_table_spec([50, 55, 88, 99], suf="[-]>" * 4 + "<" * 4)
    if k0 == "bfx80021":
        bfx_bases = [0, 10, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120]
        bfx_cmap = {}
        for c in _HEX_ALPHA:
            o = ord(c)
            best_j = min([5, 6, 9, 10], key=lambda j: 2 * j + 2 * abs(o - bfx_bases[j]))
            d = o - bfx_bases[best_j]
            up = "+" * d if d >= 0 else "-" * (-d)
            dn = "-" * d if d >= 0 else "+" * (-d)
            bfx_cmap[c] = ">" * best_j + up + "." + dn + "<" * best_j
        return "", bfx_cmap, ""
    if k0 == "inpro80034":
        inp_bases = [48, 97, 88]
        inp_cmap = {}
        for c in _HEX_ALPHA:
            o = ord(c)
            best_j = min(range(3), key=lambda j: 2 * j + 2 * abs(o - inp_bases[j]))
            d = o - inp_bases[best_j]
            up = "+" * d if d >= 0 else "-" * (-d)
            dn = "-" * d if d >= 0 else "+" * (-d)
            inp_cmap[c] = ">" * best_j + up + "." + dn + "<" * best_j
        return "", inp_cmap, ""
    if k0 == "tau80018":
        return "[", None, "])"
    if all(java_table_fn(c, k0) == c for c in _HEX_ALPHA):
        return "", None, ""
    return "", {c: java_table_fn(c, k0) for c in _HEX_ALPHA}, ""


BOUNDARY_BRIDGE_TARGETS = {
    "snip88039": "eans62",
    "rustmini82028": "skyboink08",
    "panalang82063": "bsone21",
    "apexy85003": "stackm16",
    "larz89021": "sqr16",
    "mollang79024": "rev58",
    "patina88056": "mono18",
    "tuxlang84034": "bin58044",
    "yarara92010": "somsky35",
    "pycp87035": "dollarpm28",
    "shpp81039": "fernlang",
    "autolang81036": "rsi80002",
    "neplang85060": "mindcrap80010",
    "tress91044": "fat04",
    "labscript82002": "sseg57",
    "vyb81036": "preg21",
    "saw91030": "ilvm04",
    "lynxer82031": "pascalp00",
    "steav281051": "cube58002",
    "flylang82039": "giaps28",
    "femboy91039": "peper00",
    "hobbyscript81051": "astx30",
    "loxic92013": "pacpi07",
    "nc84027": "xstrike57",
    "anakin89030": "logicg16",
    "elle81008": "underloadish80035",
    "bangla92055": "splinterretnilps80042",
    "spectator79025": "fsbf80008",
    "phelt84042": "ssbpl80013",
    "judoscript69011": "qwop80052",
    "lovax82029": "mme80049",
    "cobrust77036": "forthp80006",
    "cyva87045": "jump306",
    "piskra91035": "board57",
    "siyo81061": "brainfusck80052",
    "lamindz83061": "wudge80010",
    "scargox88006": "livingfish80033",
    "winbatch69001": "izeva80059",
    "rasfix93007": "bfmachine80038",
    "notlang82053": "mindfunc80013",
    "ionic82016": "trainfuck82038",
    "epsilon77040": "symcharic80046",
    "slew84015": "tau80018",
    "lucode82031": "heacun80008",
    "mitoy82039": "qwertycode80045",
    "pyr393009": "tooth69025",
    "cirno85061": "pada80029",
    "incan79004": "bfx80021",
    "javagony78047": "somp80034",
    "zcythe87031": "turtlebf80002",
    "little65001": "bfjumpfirst80046",
    "stealth91031": "folders06",
    "deemon79046": "freelanguage80002",
    "aevixlanguage81002": "swhoopie80018",
    "mca82032": "folat80052",
    "fitz79004": "insomnia2_80036",
    "caiman83003": "selfmodi80008",
    "ss82018": "inpro80034",
    "flitz87002": "tabrain80015",
    "nihil82037": "numble80042",
    "exec77015": "labels80008",
    "arise89008": "hexafunge68001",
    "maroon84014": "stueued80011",
    "geblang81016": "nullc79033",
    "nevaarize86006": "dlx10",
    "mamba77052": "brainfucker80043",
}


def build_boundary_bridges(java_table_fn):
    out = {}
    for bname, k0 in BOUNDARY_BRIDGE_TARGETS.items():
        if k0 == "hexafunge68001":
            out[bname] = make_hexafunge_bridge(bname)
        else:
            pref, cmap, suf = hom_bridge_spec(k0, java_table_fn)
            out[bname] = make_hom_bridge(bname, pref, cmap, suf)
    return out
