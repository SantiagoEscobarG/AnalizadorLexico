from dataclasses import dataclass
from typing import Iterator, Optional

@dataclass
class Token:
    """
    Representa un token léxico producido por el analizador.

    Attributes
    ----------
    tipo : str
        Tipo del token (por ejemplo: PALABRA_RESERVADA, IDENTIFICADOR, ENTERO, REAL, CADENA, OPERADOR, DELIMITADOR).
    valor : str
        Valor literal del token extraído del código fuente.
    """
    tipo: str
    valor: str


class ErrorLexico(Exception):
    """
    Excepción personalizada para errores léxicos.

    Se lanza cuando el analizador encuentra un símbolo desconocido o
    una construcción mal formada (por ejemplo: cadena sin cerrar).
    """
    pass


class AnalizadorLexico:
    """
    Convierte un texto fuente en una secuencia de tokens que luego pueden ser
    procesados por un parser o compilador.

    Attributes
    ----------
    texto : str
        Texto de entrada a analizar.
    posicion : int
        Posición actual en el texto.
    longitud : int
        Longitud total del texto.

    Class Attributes
    ----------------
    PALABRAS_RESERVADAS : set of str
        Conjunto de palabras clave reservadas.
    OPERADORES : list of str
        Lista de operadores soportados.
    DELIMITADORES : set of str
        Conjunto de delimitadores válidos.

    Methods
    -------
    tokens() -> Iterator[Token]
        Genera la secuencia de tokens a partir del texto fuente.
    """

    PALABRAS_RESERVADAS = {
        "class", "public", "private", "int", "double", "if", "else", "while",
        "for", "return", "void", "static", "new", "true", "false", "null"
    }

    OPERADORES = sorted({
        "==", "!=", "<=", ">=", "&&", "||", "++", "--",
        "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=",
        ">>>", "<<", ">>", "+", "-", "*", "/", "%", "!",
        "~", "&", "|", "^", "=", "<", ">", "?", ":"
    }, key=len, reverse=True)

    DELIMITADORES = {"(", ")", "{", "}", "[", "]", ";", ",", "."}

    def __init__(self, texto: str):
        """
        Inicializa el analizador léxico con el texto fuente.

        Parameters
        ----------
        texto : str
            Código fuente a analizar.
        """
        self.texto = texto
        self.longitud = len(texto)
        self.posicion = 0

    def _ver(self, k: int = 0) -> Optional[str]:
        """Devuelve el carácter en la posición actual + k sin avanzar."""
        i = self.posicion + k
        if i < self.longitud:
            return self.texto[i]
        return None

    def _avanzar(self, k: int = 1) -> None:
        """Avanza la posición actual en el texto."""
        self.posicion += k

    def _saltar_espacios_y_comentarios(self) -> None:
        """Omite espacios en blanco y comentarios (`//` y `/* ... */`)."""
        while True:
            ch = self._ver()
            if ch is None:
                return
            if ch.isspace():
                self._avanzar()
                continue
            if ch == "/" and self._ver(1) == "/":
                while self._ver() not in (None, "\n"):
                    self._avanzar()
                continue
            if ch == "/" and self._ver(1) == "*":
                self._avanzar(2)
                while True:
                    a = self._ver()
                    if a is None:
                        raise ErrorLexico("Comentario sin cerrar")
                    if a == "*" and self._ver(1) == "/":
                        self._avanzar(2)
                        break
                    self._avanzar()
                continue
            return

    def _leer_cadena(self) -> Token:
        """Lee un literal de cadena entre comillas simples o dobles."""
        comilla = self._ver()
        self._avanzar()
        buf = []
        while True:
            ch = self._ver()
            if ch is None:
                raise ErrorLexico("Cadena sin cerrar")
            if ch == "\\":
                self._avanzar()
                esc = self._ver()
                mapa = {"n": "\n", "t": "\t", "r": "\r",
                        '"': '"', "'": "'", "\\": "\\"}
                buf.append(mapa.get(esc, esc))
                self._avanzar()
                continue
            if ch == comilla:
                self._avanzar()
                break
            buf.append(ch)
            self._avanzar()
        return Token("CADENA", "".join(buf))

    def _leer_numero(self) -> Token:
        """Lee un número entero o real."""
        i = self.posicion
        punto = False
        while True:
            ch = self._ver()
            if ch is not None and ch.isdigit():
                self._avanzar()
                continue
            if ch == "." and not punto and (self._ver(1) or "").isdigit():
                punto = True
                self._avanzar()
                continue
            break
        lexema = self.texto[i:self.posicion]
        tipo = "REAL" if "." in lexema else "ENTERO"
        return Token(tipo, lexema)

    def _leer_identificador_o_reservada(self) -> Token:
        """Lee un identificador o palabra reservada."""
        i = self.posicion
        self._avanzar()
        while True:
            ch = self._ver()
            if ch is not None and (ch.isalnum() or ch == "_"):
                self._avanzar()
            else:
                break
        lexema = self.texto[i:self.posicion]
        tipo = "PALABRA_RESERVADA" if lexema in self.PALABRAS_RESERVADAS else "IDENTIFICADOR"
        return Token(tipo, lexema)

    def _leer_operador_o_delimitador(self) -> Optional[Token]:
        """Lee un operador o delimitador."""
        ch = self._ver()
        if ch is None:
            return None
        if ch in self.DELIMITADORES:
            self._avanzar()
            return Token("DELIMITADOR", ch)
        for op in self.OPERADORES:
            if self.texto.startswith(op, self.posicion):
                self._avanzar(len(op))
                return Token("OPERADOR", op)
        return None

    def tokens(self) -> Iterator[Token]:
        """
        Genera la secuencia de tokens del texto fuente.
        ------
        Token
            Cada token encontrado en el código fuente.
        ------
        ErrorLexico
            Si encuentra un símbolo no reconocido.
        """
        while True:
            self._saltar_espacios_y_comentarios()
            ch = self._ver()
            if ch is None:
                break
            if ch in ("'", '"'):
                yield self._leer_cadena()
                continue
            if ch.isdigit():
                yield self._leer_numero()
                continue
            if ch.isalpha() or ch == "_":
                yield self._leer_identificador_o_reservada()
                continue
            op_delim = self._leer_operador_o_delimitador()
            if op_delim:
                yield op_delim
                continue
            malo = self._ver()
            self._avanzar()
            raise ErrorLexico(f"Símbolo no reconocido: {malo}")
