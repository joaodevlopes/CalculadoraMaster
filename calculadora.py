#!/usr/bin/env python3
"""
Calculadora Multi-Base - Terminal
Suporta: operacoes gerais, conversao decimal/binario/hexadecimal
"""

import io
import math
import re
import sys

# Força UTF-8 no stdout para suportar caracteres de caixa no Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stdin  = io.TextIOWrapper(sys.stdin.buffer,  encoding="utf-8", errors="replace")

BANNER = r"""
╔══════════════════════════════════════════════════════╗
║          CALCULADORA MULTI-BASE  v1.0                ║
║    Decimal · Binário · Hexadecimal · Operações       ║
╚══════════════════════════════════════════════════════╝
"""

AJUDA = """
╔══════════════════ COMANDOS DISPONÍVEIS ══════════════════╗
║                                                          ║
║  OPERAÇÕES GERAIS (aceita dec, 0b..., 0x...)             ║
║    <expr>           Ex: 10 + 5 * 2                       ║
║                         0xFF + 0b1010                    ║
║                         2 ** 8   (potência)              ║
║                         15 % 4   (módulo)                ║
║                         10 / 3   (divisão real)          ║
║                         10 // 3  (divisão inteira)       ║
║                                                          ║
║  CONVERSÃO DE BASE                                       ║
║    conv <número>    Mostra dec/bin/hex do número         ║
║    dec <número>     Converte para decimal                ║
║    bin <número>     Converte para binário                ║
║    hex <número>     Converte para hexadecimal            ║
║                                                          ║
║  FUNÇÕES MATEMÁTICAS                                     ║
║    sqrt <n>         Raiz quadrada                        ║
║    log <n>          Logaritmo natural (ln)               ║
║    log10 <n>        Logaritmo base 10                    ║
║    log2 <n>         Logaritmo base 2                     ║
║    abs <n>          Valor absoluto                       ║
║    fat <n>          Fatorial                             ║
║    pow <b> <e>      Potência: base ^ expoente            ║
║                                                          ║
║  CONTROLE                                               ║
║    ajuda / help     Mostra este menu                     ║
║    limpar / clear   Limpa o histórico da sessão          ║
║    historico        Exibe histórico de cálculos          ║
║    sair / exit      Encerra a calculadora                ║
╚══════════════════════════════════════════════════════════╝
"""

historico = []


def formatar_inteiro(valor: int) -> str:
    """Formata um inteiro mostrando dec, bin e hex lado a lado."""
    dec = str(valor)
    binario = bin(valor)[2:] if valor >= 0 else "-" + bin(valor)[3:]
    hexa = hex(valor)[2:].upper() if valor >= 0 else "-" + hex(valor)[3:].upper()
    return (
        f"  DEC : {dec}\n"
        f"  BIN : {binario}\n"
        f"  HEX : {hexa}"
    )


def formatar_resultado(valor) -> str:
    """Exibe o resultado; se for inteiro, mostra as 3 bases."""
    if isinstance(valor, bool):
        return f"  Resultado: {valor}"
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    if isinstance(valor, int):
        return formatar_inteiro(valor)
    return f"  Resultado: {valor}"


def parse_numero(s: str) -> int | float:
    """Faz parse de decimal, 0b..., 0x... ."""
    s = s.strip()
    if re.fullmatch(r"-?0b[01]+", s, re.IGNORECASE):
        return int(s, 2)
    if re.fullmatch(r"-?0x[0-9a-fA-F]+", s, re.IGNORECASE):
        return int(s, 16)
    try:
        return int(s)
    except ValueError:
        return float(s)


def preparar_expr(expr: str) -> str:
    """
    Substitui literais 0b... e 0x... na expressão por seus valores decimais
    para que eval() funcione corretamente, e também expande ^ como **.
    """
    expr = expr.replace("^", "**")

    def sub_literal(m):
        tok = m.group(0)
        try:
            return str(int(tok, 0))
        except ValueError:
            return tok

    expr = re.sub(r"\b0[bB][01]+\b", sub_literal, expr)
    expr = re.sub(r"\b0[xX][0-9a-fA-F]+\b", sub_literal, expr)
    return expr


SAFE_NAMES = {
    "sqrt": math.sqrt,
    "log": math.log,
    "log2": math.log2,
    "log10": math.log10,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "abs": abs,
    "pi": math.pi,
    "e": math.e,
    "inf": math.inf,
}


def avaliar_expr(expr: str):
    expr_prep = preparar_expr(expr)
    return eval(expr_prep, {"__builtins__": {}}, SAFE_NAMES)  # noqa: S307


def processar_cmd(linha: str) -> str | None:
    """
    Processa uma linha de entrada e retorna a string de resposta,
    ou None para sair.
    """
    linha = linha.strip()
    if not linha:
        return ""

    cmd = linha.lower().split()[0]
    resto = linha[len(cmd):].strip()

    # --- sair ---
    if cmd in ("sair", "exit", "quit"):
        return None

    # --- ajuda ---
    if cmd in ("ajuda", "help"):
        return AJUDA

    # --- limpar histórico ---
    if cmd in ("limpar", "clear"):
        historico.clear()
        return "  Histórico limpo."

    # --- histórico ---
    if cmd == "historico":
        if not historico:
            return "  Histórico vazio."
        linhas = [f"  {i+1:3}. {e}" for i, e in enumerate(historico)]
        return "\n".join(linhas)

    # --- conv <n>: mostra as 3 bases ---
    if cmd == "conv":
        try:
            val = parse_numero(resto)
            if isinstance(val, float) and not val.is_integer():
                return f"  conv requer número inteiro. Recebido: {val}"
            val = int(val)
            historico.append(f"conv {resto} → dec={val}")
            return formatar_inteiro(val)
        except Exception as exc:
            return f"  Erro: {exc}"

    # --- dec / bin / hex <n> ---
    if cmd in ("dec", "bin", "hex"):
        try:
            val = parse_numero(resto)
            if isinstance(val, float) and not val.is_integer():
                return f"  Conversão requer número inteiro. Recebido: {val}"
            val = int(val)
            if cmd == "dec":
                res = str(val)
            elif cmd == "bin":
                res = bin(val)[2:] if val >= 0 else "-" + bin(val)[3:]
            else:
                res = hex(val)[2:].upper() if val >= 0 else "-" + hex(val)[3:].upper()
            historico.append(f"{cmd} {resto} → {res}")
            return f"  {res}"
        except Exception as exc:
            return f"  Erro: {exc}"

    # --- sqrt <n> ---
    if cmd == "sqrt":
        try:
            val = parse_numero(resto)
            res = math.sqrt(float(val))
            historico.append(f"sqrt({resto}) = {res}")
            return f"  {res}"
        except Exception as exc:
            return f"  Erro: {exc}"

    # --- log <n>, log10 <n>, log2 <n> ---
    if cmd in ("log", "log10", "log2"):
        try:
            val = float(parse_numero(resto))
            if cmd == "log":
                res = math.log(val)
            elif cmd == "log10":
                res = math.log10(val)
            else:
                res = math.log2(val)
            historico.append(f"{cmd}({resto}) = {res}")
            return f"  {res}"
        except Exception as exc:
            return f"  Erro: {exc}"

    # --- abs <n> ---
    if cmd == "abs":
        try:
            val = parse_numero(resto)
            res = abs(val)
            historico.append(f"abs({resto}) = {res}")
            return formatar_resultado(res)
        except Exception as exc:
            return f"  Erro: {exc}"

    # --- fat <n> ---
    if cmd == "fat":
        try:
            val = int(parse_numero(resto))
            if val < 0:
                return "  Fatorial não definido para negativos."
            res = math.factorial(val)
            historico.append(f"fat({resto}) = {res}")
            return formatar_resultado(res)
        except Exception as exc:
            return f"  Erro: {exc}"

    # --- pow <base> <exp> ---
    if cmd == "pow":
        partes = resto.split()
        if len(partes) != 2:
            return "  Uso: pow <base> <expoente>"
        try:
            b = parse_numero(partes[0])
            e = parse_numero(partes[1])
            res = b ** e
            historico.append(f"pow({partes[0]}, {partes[1]}) = {res}")
            return formatar_resultado(res)
        except Exception as exc:
            return f"  Erro: {exc}"

    # --- expressão geral ---
    try:
        res = avaliar_expr(linha)
        historico.append(f"{linha} = {res}")
        return formatar_resultado(res)
    except ZeroDivisionError:
        return "  Erro: divisão por zero."
    except Exception as exc:
        return f"  Erro na expressão: {exc}"


def main():
    print(BANNER)
    print('  Digite "ajuda" para ver todos os comandos.\n')

    while True:
        try:
            entrada = input("calc> ")
        except (EOFError, KeyboardInterrupt):
            print("\n  Encerrando calculadora. Até mais!")
            sys.exit(0)

        resposta = processar_cmd(entrada)
        if resposta is None:
            print("  Encerrando calculadora. Até mais!")
            break
        if resposta:
            print(resposta)


if __name__ == "__main__":
    main()
