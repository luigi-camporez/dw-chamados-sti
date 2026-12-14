"""
Leitor de dump MySQL (mysqldump) sem precisar de um servidor MySQL.

Lê os blocos CREATE TABLE (para descobrir os nomes das colunas) e os
comandos INSERT INTO ... VALUES (...),(...); convertendo cada tupla em
uma lista de valores Python. Trata strings com aspas simples, escapes
do MySQL (\\' \\" \\n \\r \\t \\0 \\\\ \\Z) e o literal NULL.
"""
import re

_CREATE_RE = re.compile(r"CREATE TABLE `(?P<tabela>\w+)` \((?P<corpo>.*?)\n\)", re.S)
_COL_RE = re.compile(r"^\s*`(?P<col>\w+)`\s", re.M)
_INSERT_RE = re.compile(r"^INSERT INTO `(?P<tabela>\w+)` VALUES ", re.M)

_ESCAPES = {"0": "\0", "n": "\n", "r": "\r", "t": "\t", "Z": "\x1a",
            "\\": "\\", "'": "'", '"': '"', "b": "\b"}


def _converter_literal(token: str):
    """Converte um literal não-string (número / NULL) para Python."""
    token = token.strip()
    if token.upper() == "NULL":
        return None
    try:
        return int(token)
    except ValueError:
        try:
            return float(token)
        except ValueError:
            return token


def _parse_values(texto: str, inicio: int):
    """Percorre 'VALUES (..),(..);' a partir de `inicio` e devolve (linhas, fim)."""
    linhas, linha, buf = [], [], []
    i, n = inicio, len(texto)
    em_string = False
    dentro_tupla = False
    eh_string = False
    while i < n:
        c = texto[i]
        if em_string:
            if c == "\\":
                prox = texto[i + 1]
                buf.append(_ESCAPES.get(prox, prox))
                i += 2
                continue
            if c == "'":
                if i + 1 < n and texto[i + 1] == "'":   # '' dentro de string
                    buf.append("'")
                    i += 2
                    continue
                em_string = False
            else:
                buf.append(c)
            i += 1
            continue

        if c == "'":
            em_string = True
            eh_string = True
        elif c == "(" and not dentro_tupla:
            dentro_tupla = True
            linha, buf, eh_string = [], [], False
        elif c == "," and dentro_tupla:
            linha.append("".join(buf) if eh_string else _converter_literal("".join(buf)))
            buf, eh_string = [], False
        elif c == ")" and dentro_tupla:
            linha.append("".join(buf) if eh_string else _converter_literal("".join(buf)))
            linhas.append(linha)
            dentro_tupla = False
        elif c == ";" and not dentro_tupla:
            return linhas, i + 1
        elif dentro_tupla:
            buf.append(c)
        i += 1
    return linhas, i


def ler_dump(caminho: str, encoding: str = "utf-8"):
    """Devolve {tabela: {"colunas": [...], "linhas": [[...], ...]}}."""
    with open(caminho, encoding=encoding) as f:
        texto = f.read()

    tabelas = {}
    for m in _CREATE_RE.finditer(texto):
        colunas = _COL_RE.findall(m.group("corpo"))
        tabelas[m.group("tabela")] = {"colunas": colunas, "linhas": []}

    for m in _INSERT_RE.finditer(texto):
        nome = m.group("tabela")
        linhas, _ = _parse_values(texto, m.end())
        tabelas.setdefault(nome, {"colunas": [], "linhas": []})["linhas"].extend(linhas)

    for nome, t in tabelas.items():
        for ln in t["linhas"]:
            if len(ln) != len(t["colunas"]):
                raise ValueError(f"Tabela {nome}: tupla com {len(ln)} valores, "
                                 f"esperado {len(t['colunas'])}: {ln[:3]}")
    return tabelas
