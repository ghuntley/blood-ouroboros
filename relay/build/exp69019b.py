import json

D = "__INSERT_TABLE__"
SLOT = "__EXP690_SLOT__"


class Source(str):
    pass


def _check_raw(raw):
    assert isinstance(raw, str) and raw.isascii(), "raw must be ASCII str"
    assert raw.count(D) == 1, "raw must contain __INSERT_TABLE__ exactly once"
    return raw.split(D)


def emit_cql(raw):
    a, b = _check_raw(raw)
    body = a.replace("'", "''") + D + b.replace("'", "''")
    t = Source(
        "CREATE KEYSPACE _w WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1};\n"
        "USE _w;\n"
        "CREATE TABLE out (id int PRIMARY KEY, v text);\n"
        f"INSERT INTO out (id, v) VALUES (1, '{body}');\n"
        "SELECT v FROM out WHERE id = 1;\n"
    )
    t.raw = raw
    return t


labels = {
    "cql69019": ["CQL", "Apache Cassandra Query Language (CQL3) / QuickJS WASI"],
}

wrap = {
    "cql69019": emit_cql,
}

bad = {
    "cql69019": [
        "SELECT * FROM missing_tbl;",
        "CREATE TABLE t (id int PRIMARY KEY) INSERT",
        "INSERT INTO t (id) VALUES ('unterminated);",
    ],
}


def register(reg):
    reg(
        "cql69019",
        "qjs",
        ["--std", "--script", "/tools/exp69019b_cql69019.js"],
        [
            (
                "CREATE KEYSPACE app WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1};\n"
                "USE app;\n"
                "CREATE TABLE users (id int PRIMARY KEY, name text, role text);\n"
                "INSERT INTO users (id, name, role) VALUES (2, 'Linus', 'kernel');\n"
                "INSERT INTO users (id, name, role) VALUES (1, 'Ada', 'compiler');\n"
                "SELECT id, name FROM users WHERE id >= 1 ORDER BY id ASC ALLOW FILTERING;\n",
                "1|Ada\n2|Linus",
            ),
            (
                "CREATE KEYSPACE shop WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1};\n"
                "USE shop;\n"
                "CREATE TABLE orders (id int PRIMARY KEY, qty int, tags set<text>);\n"
                "BEGIN BATCH\n"
                "  INSERT INTO orders (id, qty, tags) VALUES (10, 4, {'fast', 'oss'});\n"
                "  INSERT INTO orders (id, qty, tags) VALUES (20, 6, {'core'});\n"
                "  UPDATE orders SET qty = 9 WHERE id = 10;\n"
                "APPLY BATCH;\n"
                "SELECT COUNT(*), SUM(qty) FROM orders;\n",
                "2|15",
            ),
            (
                "CREATE TABLE kv (k text PRIMARY KEY, v text);\n"
                "INSERT INTO kv (k, v) VALUES ('a', 'first');\n"
                "INSERT INTO kv (k, v) VALUES ('a', 'second') IF NOT EXISTS;\n"
                "INSERT INTO kv (k, v) VALUES ('b', 'drop');\n"
                "DELETE FROM kv WHERE k = 'b';\n"
                "SELECT v FROM kv WHERE k = 'a';\n",
                "first",
            ),
        ],
        "cassandra.apache.org/doc/latest/cassandra/cql/",
    )


def dyn(d, k=None):
    return d


def _slot(t):
    m = SLOT
    while m in t:
        m += "_"
    return m


def js_wrap(t):
    assert t.count(D) == 1
    m = _slot(t)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(t.replace(D, m))}.split({json.dumps(m)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    m = _slot(t)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({repr(t.replace(D, m))}.replace({repr(m)}, d), end='')\n"
    )
