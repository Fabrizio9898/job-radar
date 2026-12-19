"""Las regex de config.json mostradas como listas de términos, para no tener que leer regex."""
import re

ERRORES = (
    ("missing ), unterminated subpattern", "tiene un paréntesis \"(\" sin cerrar"),
    ("unbalanced parenthesis", "tiene un paréntesis \")\" de más"),
    ("unterminated character set", "tiene un corchete \"[\" sin cerrar"),
    ("nothing to repeat", "tiene un *, + o ? sin nada antes (si buscás ese símbolo, escribilo con \\ delante)"),
    ("multiple repeat", "tiene símbolos de repetición seguidos (por ejemplo ++)"),
    ("bad escape", "tiene una barra invertida \\ que no corresponde"),
    ("look-behind requires fixed-width", "tiene un (?<! ... ) de largo variable"),
)


def partir(regex):
    """'a|b(c|d)|[x|y]' -> ['a', 'b(c|d)', '[x|y]']: corta solo en los | de primer nivel."""
    partes, actual, nivel, en_clase, i = [], [], 0, False, 0
    regex = regex or ""
    while i < len(regex):
        c = regex[i]
        if c == "\\" and i + 1 < len(regex):
            actual.append(regex[i:i + 2])
            i += 2
            continue
        if en_clase:
            en_clase = c != "]"
        elif c == "[":
            en_clase = True
        elif c == "(":
            nivel += 1
        elif c == ")":
            nivel -= 1
        elif c == "|" and nivel == 0:
            partes.append("".join(actual))
            actual = []
            i += 1
            continue
        actual.append(c)
        i += 1
    partes.append("".join(actual))
    return [p for p in partes if p != ""]


def unir(terminos):
    return "|".join(t.strip() for t in terminos if t and t.strip())


def error_de(regex):
    """None si la regex es válida; si no, una explicación en castellano."""
    try:
        re.compile(regex or "")
        return None
    except re.error as e:
        mensaje = str(e)
        for clave, texto in ERRORES:
            if clave in mensaje:
                return texto
        return f"no es válida ({mensaje})"


def termino_seguro(texto):
    """Lo que escribe el usuario: si no es una regex válida (ej. 'c++' o '(abc'), se toma literal."""
    texto = texto.strip()
    # 'c++' compila (cuantificador posesivo) pero nadie lo escribe con esa intención.
    return texto if error_de(texto) is None and "++" not in texto else re.escape(texto)
