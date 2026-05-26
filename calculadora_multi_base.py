#!/usr/bin/env python3
# =============================================================
# IMPORTAÇÕES
# =============================================================

import io    # Ajuda a configurar como o texto aparece no terminal
import math  # Tem funções matemáticas prontas: raiz, log, etc.
import re    # Ajuda a encontrar padrões dentro de textos
import sys   # Permite falar com o sistema operacional (Windows/Linux/Mac)

# =============================================================
# CONFIGURAÇÃO DO TERMINAL
# =============================================================
# garante que letras com acento (á, ê, ç, etc.) apareçam
# corretamente no terminal, especialmente no Windows.
# os acentos podem virar símbolos estranhos.

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stdin  = io.TextIOWrapper(sys.stdin.buffer,  encoding="utf-8", errors="replace")

# =============================================================
# TEXTOS QUE APARECEM NA TELA
# =============================================================
# Variáveis escritas em MAIÚSCULO são uma convenção para dizer:
# "esse valor nunca muda enquanto o programa está rodando".
# É tipo uma placa de rua — ela fica fixa no lugar.

# Esse texto aparece quando o programa inicia
TEXTO_DE_BOAS_VINDAS = r"""
╔══════════════════════════════════════════════════════╗
║          CALCULADORA MULTI-BASE  v1.0                ║
║    Decimal · Binário · Hexadecimal · Operações       ║
╚══════════════════════════════════════════════════════╝
"""

# Esse texto aparece quando o usuário digita "ajuda"
TEXTO_DE_AJUDA = """
╔══════════════════ COMANDOS DISPONÍVEIS ══════════════════╗
║                                                          ║
║  OPERAÇÕES GERAIS (aceita dec, 0b..., 0x...)             ║
║    <expressão>      Ex: 10 + 5 * 2                       ║
║                         0xFF + 0b1010                    ║
║                         2 ** 8   (potência)              ║
║                         15 % 4   (módulo/resto)          ║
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
║  CONTROLE                                                ║
║    ajuda / help     Mostra este menu                     ║
║    limpar / clear   Limpa o histórico da sessão          ║
║    historico        Exibe histórico de cálculos          ║
║    sair / exit      Encerra a calculadora                ║
╚══════════════════════════════════════════════════════════╝
"""

# =============================================================
# HISTÓRICO DE CÁLCULOS
# =============================================================
# Uma lista que começa vazia e vai guardando cada cálculo feito.
# Funciona como um caderno: cada vez que você faz um cálculo,
# a calculadora anota no caderno.
#
# lista.append(alguma_coisa) → adiciona um item no final da lista
# lista.clear()              → apaga tudo da lista

lista_com_todos_os_calculos_feitos = []

# =============================================================
# FUNÇÕES MATEMÁTICAS PERMITIDAS
# =============================================================
# O programa usa uma função chamada eval() que consegue calcular
# expressões escritas como texto. Por exemplo:
#   eval("10 + 5 * 2")  →  20
#
# O problema é que eval() é poderosa demais: se alguém digitar
# um comando malicioso, ela executaria sem reclamar.
#
# A solução é criar um dicionário com SOMENTE as funções
# que queremos liberar. O eval() vai poder usar apenas essas.
#
# Dicionário em Python funciona assim:
#   {"nome_que_o_usuario_digita": função_real_do_python}

FUNCOES_QUE_O_EVAL_PODE_USAR = {
    "sqrt"  : math.sqrt,   # raiz quadrada:    sqrt(9)  = 3.0
    "log"   : math.log,    # logaritmo natural: log(1)  = 0.0
    "log2"  : math.log2,   # logaritmo base 2: log2(8) = 3.0
    "log10" : math.log10,  # logaritmo base 10: log10(100) = 2.0
    "sin"   : math.sin,    # seno (em radianos)
    "cos"   : math.cos,    # cosseno (em radianos)
    "tan"   : math.tan,    # tangente (em radianos)
    "abs"   : abs,         # valor absoluto: abs(-7) = 7
    "pi"    : math.pi,     # o número pi: 3.14159...
    "e"     : math.e,      # o número de Euler: 2.71828...
    "inf"   : math.inf,    # infinito
}


# =============================================================
# FUNÇÕES DO PROGRAMA
# =============================================================
# Uma "função" é um bloco de código com nome próprio que faz
# uma tarefa específica. Você chama pelo nome e ela executa.
# É como apertar um botão: botão "sqrt" → calcula raiz quadrada.
#
# def nome_da_funcao(parametro):
#     # código que ela executa
#     return resultado
# =============================================================


def mostrar_numero_nas_tres_bases(numero):
    """
    Recebe um número inteiro e monta um texto mostrando
    esse mesmo número em decimal, binário e hexadecimal.

    Exemplo: se você passar 255, ela retorna:
      DEC : 255
      BIN : 11111111
      HEX : FF
    """

    # Decimal é simples: só transforma o número em texto
    numero_em_decimal = str(numero)

    # ── Binário ──────────────────────────────────────────────
    # A função bin() do Python converte para binário, mas sempre
    # coloca "0b" na frente: bin(5) → "0b101"
    # Nós não queremos o "0b", então pulamos os 2 primeiros caracteres: [2:]
    #
    # Para número negativo bin(-5) → "-0b101"
    # Aí pulamos 3 caracteres: [3:] e colocamos o "-" na mão

    if numero >= 0:
        # Número positivo: bin(10) → "0b1010" → pegamos só "1010"
        numero_em_binario = bin(numero)[2:]
    else:
        # Número negativo: bin(-10) → "-0b1010" → pegamos "1010" e juntamos com "-"
        numero_em_binario = "-" + bin(numero)[3:]

    # ── Hexadecimal ──────────────────────────────────────────
    # A função hex() funciona igual: hex(255) → "0xff"
    # Pulamos o "0x" com [2:] e deixamos as letras maiúsculas com .upper()
    # Exemplo: "0xff" → "ff" → "FF"

    if numero >= 0:
        numero_em_hexadecimal = hex(numero)[2:].upper()
    else:
        numero_em_hexadecimal = "-" + hex(numero)[3:].upper()

    # Monta o texto final com as três linhas e retorna
    texto_formatado = (
        f"  DEC : {numero_em_decimal}\n"
        f"  BIN : {numero_em_binario}\n"
        f"  HEX : {numero_em_hexadecimal}"
    )
    return texto_formatado


def preparar_resultado_para_mostrar(resultado):
    """
    Recebe o resultado de um cálculo qualquer e decide
    o melhor jeito de mostrá-lo pro usuário.

    - Se for True ou False → mostra direto
    - Se for um número inteiro → mostra nas três bases
    - Se for 9.0 (float que na verdade é inteiro) → trata como inteiro
    - Se for 3.14 (float com casas decimais) → mostra normal
    """

    # ── Caso especial: True / False ──────────────────────────
    # Em Python, True e False são tecnicamente números (True=1, False=0).
    # Por isso precisamos checar isso PRIMEIRO, antes de checar se é int.
    # Se não fizermos isso, True apareceria como "DEC: 1  BIN: 1  HEX: 1"
    # o que seria confuso.

    if isinstance(resultado, bool):
        # isinstance(x, tipo) verifica se x é do tipo informado
        return f"  Resultado: {resultado}"

    # ── Float que é na verdade inteiro ───────────────────────
    # Algumas operações retornam 9.0 em vez de 9.
    # .is_integer() verifica se o float não tem parte decimal.
    # Se for 9.0 → convertemos para 9 e tratamos como inteiro.

    if isinstance(resultado, float) and resultado.is_integer():
        resultado = int(resultado)

    # ── Número inteiro → mostra nas três bases ───────────────
    if isinstance(resultado, int):
        return mostrar_numero_nas_tres_bases(resultado)

    # ── Float com casas decimais (ex: 3.14) → mostra normal ──
    return f"  Resultado: {resultado}"


def converter_texto_para_numero(texto):
    """
    O usuário digita tudo como texto. Esta função pega esse
    texto e transforma no número correto.

    Ela entende três formatos:
      - "0b101"  → binário  → vira o inteiro 5
      - "0xFF"   → hexadec  → vira o inteiro 255
      - "42"     → decimal  → vira o inteiro 42
      - "3.14"   → decimal  → vira o float   3.14
    """

    texto = texto.strip()  # Remove espaços no início e no fim

    # ── Verifica se é binário ────────────────────────────────
    # re.fullmatch verifica se o texto inteiro combina com um padrão.
    # O padrão r"-?0b[01]+" significa:
    #   -?    → sinal negativo opcional
    #   0b    → os caracteres literais "0" e "b"
    #   [01]+ → um ou mais caracteres que sejam "0" ou "1"

    if re.fullmatch(r"-?0b[01]+", texto, re.IGNORECASE):
        # int(texto, 2) converte da base 2 (binário) para inteiro
        return int(texto, 2)

    # ── Verifica se é hexadecimal ────────────────────────────
    # [0-9a-fA-F]+ → dígitos de 0 a 9 OU letras de a até f (maiúsc. ou minúsc.)

    if re.fullmatch(r"-?0x[0-9a-fA-F]+", texto, re.IGNORECASE):
        # int(texto, 16) converte da base 16 (hexadecimal) para inteiro
        return int(texto, 16)

    # ── Tenta como inteiro decimal ───────────────────────────
    # try: tenta fazer algo
    # except: se der erro, faz outra coisa

    try:
        return int(texto)
    except ValueError:
        # Se int() falhar (ex: o texto é "3.14"), tenta como float
        return float(texto)


def preparar_expressao_antes_de_calcular(expressao):
    """
    Antes de calcular uma expressão digitada pelo usuário,
    precisamos fazer dois ajustes:

    1. Trocar ^ por **
       Por quê? Em Python, a potência é ** (ex: 2**8 = 256).
       Mas muita gente digita ^ achando que é potência.
       Então trocamos pra não dar erro.

    2. Converter 0b... e 0x... para decimal dentro da expressão
       Por quê? A função eval() às vezes não entende números
       binários e hexadecimais dentro de expressões compostas.
       Então convertemos antes. Ex: "0xFF + 0b1010" → "255 + 10"
    """

    # Passo 1: troca ^ por **
    expressao = expressao.replace("^", "**")

    # Passo 2: função auxiliar que será chamada pelo re.sub abaixo.
    # re.sub encontra todos os trechos que combinam com o padrão
    # e substitui cada um pelo que essa função retornar.
    def trocar_literal_por_decimal(pedaco_encontrado):
        texto_do_pedaco = pedaco_encontrado.group(0)  # pega o trecho encontrado
        try:
            # int(x, 0) descobre a base automaticamente (0b → 2, 0x → 16)
            return str(int(texto_do_pedaco, 0))
        except ValueError:
            return texto_do_pedaco  # se falhar, deixa como está

    # Substitui todos os binários (0b...) na expressão
    expressao = re.sub(r"\b0[bB][01]+\b", trocar_literal_por_decimal, expressao)

    # Substitui todos os hexadecimais (0x...) na expressão
    expressao = re.sub(r"\b0[xX][0-9a-fA-F]+\b", trocar_literal_por_decimal, expressao)

    return expressao


def calcular_expressao(expressao_digitada):
    """
    Calcula o resultado de uma expressão matemática escrita como texto.
    Exemplo: calcular_expressao("10 + 5 * 2") → 20

    Usa a função eval() do Python, mas de forma segura:
    só as funções do dicionário FUNCOES_QUE_O_EVAL_PODE_USAR
    estão disponíveis. Tudo o mais está bloqueado.
    """

    expressao_pronta = preparar_expressao_antes_de_calcular(expressao_digitada)

    # eval() executa a string como se fosse código Python.
    # {"__builtins__": {}} bloqueia TUDO que é nativo do Python.
    # FUNCOES_QUE_O_EVAL_PODE_USAR libera só o que é seguro.
    return eval(expressao_pronta, {"__builtins__": {}}, FUNCOES_QUE_O_EVAL_PODE_USAR)


# =============================================================
# FUNÇÃO PRINCIPAL: LÊ O QUE O USUÁRIO DIGITOU E RESPONDE
# =============================================================

def responder_ao_usuario(linha_digitada):
    """
    Essa é a função mais importante do programa.
    Ela recebe uma linha que o usuário digitou e decide
    o que fazer com ela.

    Retorna:
      - Um texto com a resposta → para exibir na tela
      - None                    → para encerrar o programa
    """

    # Remove espaços em branco no começo e no fim da linha
    linha = linha_digitada.strip()

    # Se a linha estiver vazia (usuário só apertou Enter), ignora
    if not linha:
        return ""

    # Separa a linha em duas partes:
    #   - O primeiro pedaço é o "comando" (ex: "sqrt", "conv", "10")
    #   - O resto é o "argumento" (ex: "25", "0xFF", "+ 5 * 2")
    #
    # .lower() transforma em minúsculas para não importar se o
    # usuário digitou "SQRT" ou "Sqrt" ou "sqrt" — todos viram "sqrt"
    #
    # .split() quebra o texto em palavras separadas por espaço
    # e pega só a primeira: .split()[0]
    #
    # Exemplo: linha = "sqrt 25"
    #   comando   = "sqrt"
    #   argumento = "25"

    comando   = linha.lower().split()[0]
    argumento = linha[len(comando):].strip()

    # ── SAIR ─────────────────────────────────────────────────
    # Retornar None é o sinal para o loop principal parar.

    if comando in ("sair", "exit", "quit"):
        return None

    # ── AJUDA ─────────────────────────────────────────────────

    if comando in ("ajuda", "help"):
        return TEXTO_DE_AJUDA

    # ── LIMPAR HISTÓRICO ──────────────────────────────────────

    if comando in ("limpar", "clear"):
        lista_com_todos_os_calculos_feitos.clear()
        return "  Histórico limpo."

    # ── MOSTRAR HISTÓRICO ─────────────────────────────────────

    if comando == "historico":
        if not lista_com_todos_os_calculos_feitos:
            return "  Histórico vazio."

        # enumerate() percorre a lista e dá o índice e o valor ao mesmo tempo:
        # índice 0 → item "sqrt(25) = 5.0"
        # índice 1 → item "10 + 5 = 15"
        # Somamos +1 ao índice para que a contagem comece em 1 (não em 0)

        linhas_do_historico = []
        for indice, calculo_feito in enumerate(lista_com_todos_os_calculos_feitos):
            numero_da_linha = indice + 1
            linhas_do_historico.append(f"  {numero_da_linha:3}. {calculo_feito}")

        return "\n".join(linhas_do_historico)

    # ── CONV: mostrar número nas três bases ───────────────────
    # Exemplo: "conv 255" mostra DEC=255, BIN=11111111, HEX=FF

    if comando == "conv":
        try:
            numero = converter_texto_para_numero(argumento)

            # conv só funciona com inteiros. 3.14 não tem representação binária simples.
            if isinstance(numero, float) and not numero.is_integer():
                return f"  Erro: 'conv' só funciona com números inteiros. Você digitou: {numero}"

            numero_inteiro = int(numero)

            # Salva no histórico e retorna o resultado formatado
            lista_com_todos_os_calculos_feitos.append(f"conv {argumento} → dec={numero_inteiro}")
            return mostrar_numero_nas_tres_bases(numero_inteiro)

        except Exception as erro:
            return f"  Erro: {erro}"

    # ── DEC / BIN / HEX: converter para uma base específica ──
    # Exemplo: "bin 255" → "11111111"
    # Exemplo: "hex 255" → "FF"
    # Exemplo: "dec 0xFF" → "255"

    if comando in ("dec", "bin", "hex"):
        try:
            numero = converter_texto_para_numero(argumento)

            if isinstance(numero, float) and not numero.is_integer():
                return f"  Erro: conversão de base só funciona com inteiros. Você digitou: {numero}"

            numero_inteiro = int(numero)

            if comando == "dec":
                resultado = str(numero_inteiro)

            elif comando == "bin":
                if numero_inteiro >= 0:
                    resultado = bin(numero_inteiro)[2:]
                else:
                    resultado = "-" + bin(numero_inteiro)[3:]

            else:  # comando == "hex"
                if numero_inteiro >= 0:
                    resultado = hex(numero_inteiro)[2:].upper()
                else:
                    resultado = "-" + hex(numero_inteiro)[3:].upper()

            lista_com_todos_os_calculos_feitos.append(f"{comando} {argumento} → {resultado}")
            return f"  {resultado}"

        except Exception as erro:
            return f"  Erro: {erro}"

    # ── SQRT: raiz quadrada ───────────────────────────────────
    # Exemplo: "sqrt 9" → 3.0

    if comando == "sqrt":
        try:
            numero = converter_texto_para_numero(argumento)
            resultado = math.sqrt(float(numero))
            lista_com_todos_os_calculos_feitos.append(f"sqrt({argumento}) = {resultado}")
            return f"  {resultado}"

        except Exception as erro:
            return f"  Erro: {erro}"

    # ── LOG / LOG10 / LOG2: logaritmos ────────────────────────

    if comando in ("log", "log10", "log2"):
        try:
            numero = float(converter_texto_para_numero(argumento))

            if comando == "log":
                resultado = math.log(numero)      # logaritmo natural (base e)
            elif comando == "log10":
                resultado = math.log10(numero)    # logaritmo base 10
            else:
                resultado = math.log2(numero)     # logaritmo base 2

            lista_com_todos_os_calculos_feitos.append(f"{comando}({argumento}) = {resultado}")
            return f"  {resultado}"

        except Exception as erro:
            return f"  Erro: {erro}"

    # ── ABS: valor absoluto ───────────────────────────────────
    # Remove o sinal negativo de um número.
    # Exemplo: abs(-42) → 42

    if comando == "abs":
        try:
            numero = converter_texto_para_numero(argumento)
            resultado = abs(numero)
            lista_com_todos_os_calculos_feitos.append(f"abs({argumento}) = {resultado}")
            return preparar_resultado_para_mostrar(resultado)

        except Exception as erro:
            return f"  Erro: {erro}"

    # ── FAT: fatorial ─────────────────────────────────────────
    # Fatorial de 5 = 5 × 4 × 3 × 2 × 1 = 120
    # Escrito em matemática como 5!

    if comando == "fat":
        try:
            numero_inteiro = int(converter_texto_para_numero(argumento))

            if numero_inteiro < 0:
                return "  Erro: fatorial não existe para números negativos."

            resultado = math.factorial(numero_inteiro)
            lista_com_todos_os_calculos_feitos.append(f"fat({argumento}) = {resultado}")
            return preparar_resultado_para_mostrar(resultado)

        except Exception as erro:
            return f"  Erro: {erro}"

    # ── POW: potência ─────────────────────────────────────────
    # Exemplo: "pow 2 8" → 2 elevado a 8 → 256
    # Precisa de dois números: a base e o expoente.

    if comando == "pow":
        partes = argumento.split()  # separa em duas palavras

        if len(partes) != 2:
            return "  Uso: pow <base> <expoente>    Exemplo: pow 2 8"

        try:
            base     = converter_texto_para_numero(partes[0])
            expoente = converter_texto_para_numero(partes[1])
            resultado = base ** expoente  # ** é o operador de potência em Python

            lista_com_todos_os_calculos_feitos.append(f"pow({partes[0]}, {partes[1]}) = {resultado}")
            return preparar_resultado_para_mostrar(resultado)

        except Exception as erro:
            return f"  Erro: {erro}"

    # ── EXPRESSÃO GERAL ───────────────────────────────────────
    # Se o programa chegou até aqui, não reconheceu nenhum comando
    # específico. Então tenta calcular a linha inteira como uma
    # expressão matemática.
    #
    # Exemplos que cairiam aqui:
    #   "10 + 5 * 2"
    #   "0xFF + 0b1010"
    #   "2 ** 8"

    try:
        resultado = calcular_expressao(linha)
        lista_com_todos_os_calculos_feitos.append(f"{linha} = {resultado}")
        return preparar_resultado_para_mostrar(resultado)

    except ZeroDivisionError:
        return "  Erro: não é possível dividir por zero."

    except Exception as erro:
        return f"  Erro ao calcular: {erro}"


# =============================================================
# FUNÇÃO MAIN: O CORAÇÃO DO PROGRAMA
# =============================================================
# main() é onde tudo começa quando você roda o programa.
# Ela mostra a tela inicial e fica em loop esperando o usuário
# digitar algo — até que o usuário diga "sair".

def main():
    """
    Inicia a calculadora, mostra o banner e entra no loop principal.
    O loop lê uma linha, processa, exibe a resposta, e repete.
    """

    print(TEXTO_DE_BOAS_VINDAS)
    print('  Digite "ajuda" para ver os comandos disponíveis.\n')

    # Loop infinito: while True significa "repita para sempre"
    # O único jeito de sair é com o comando "break" (ou "sair")
    while True:

        # Tenta ler o que o usuário digitou
        try:
            linha_do_usuario = input("calc> ")
            # "calc> " é o texto que aparece antes do cursor,
            # indicando que a calculadora está esperando um comando

        except (EOFError, KeyboardInterrupt):
            # EOFError: acontece quando o arquivo de entrada acaba
            # KeyboardInterrupt: acontece quando o usuário aperta Ctrl+C
            # Em ambos os casos, encerramos educadamente.
            print("\n  Encerrando calculadora. Até mais!")
            sys.exit(0)  # sys.exit(0) encerra o programa com sucesso

        # Manda a linha para a função que vai decidir o que fazer
        resposta = responder_ao_usuario(linha_do_usuario)

        # Se a resposta for None, o usuário digitou "sair"
        if resposta is None:
            print("  Encerrando calculadora. Até mais!")
            break  # "break" sai do loop while imediatamente

        # Se tiver alguma resposta para mostrar, mostra
        if resposta:
            print(resposta)


# =============================================================
# PONTO DE PARTIDA DO PROGRAMA
# =============================================================
# Esta linha verifica se este arquivo está sendo executado
# diretamente (ex: "python calculadora.py") ou se está sendo
# importado por outro arquivo.
#
# __name__ é uma variável especial do Python:
#   - Se o arquivo foi rodado diretamente: __name__ == "__main__"
#   - Se foi importado por outro arquivo: __name__ == "calculadora"
#
# Isso garante que a calculadora só inicia quando você rodar
# ela diretamente, não quando outro programa importar este arquivo.

if __name__ == "__main__":
    main()
