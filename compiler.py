"""
Script principal para compilação de LiteScript
Usa o lexer e parser gerados pelo ANTLR junto com análise semântica
"""

import os
import sys
import argparse
import subprocess
from antlr4 import *
from gen.LiteScriptLexer import LiteScriptLexer
from gen.LiteScriptParser import LiteScriptParser
from semantic_analyzer import SemanticAnalyzer
from discovery_visitor import DiscoveryVisitor
from utils import *
from code_generator import generate_ir


def get_line_snippet(input_stream: InputStream, line_number: int) -> str:
    """Retorna uma linha específica do InputStream com destaque"""
    lines = input_stream.getText(0, input_stream.size).splitlines()
    if 1 <= line_number <= len(lines):
        return f"{lines[line_number - 1]}"
    return "Linha não disponível."


def run_executable(path, arguments):
    cmd = [path] + arguments
    process = subprocess.Popen(cmd)
    try:
        process.wait()
    except KeyboardInterrupt:
        process.terminate()
        print(f"\n{YELLOW}Execução interrompida pelo usuário{RESET}")
        sys.exit(1)


def main():
    parser_args = argparse.ArgumentParser(
        description="Compilador LiteScript - Análise léxica, sintática e semântica"
    )
    parser_args.add_argument(
        "arquivo_entrada",
        nargs="?",
        default="tests/errors.lts",
        help="Arquivo de entrada para análise",
    )
    parser_args.add_argument(
        "-d", "--debug", action="store_true", help="Ativa o modo de debug"
    )
    parser_args.add_argument(
        "-i",
        "--ir",
        dest="ir",
        nargs="?",
        const=True,
        default=False,
        help="Emite LLVM IR em arquivo .ll (opcionalmente fornece caminho)",
    )
    parser_args.add_argument(
        "-c",
        "--compile",
        dest="compile",
        nargs="?",
        const=True,
        default=False,
        help="Compila para .exe usando clang (opcionalmente fornece caminho)",
    )
    parser_args.add_argument(
        "-e",
        "--execute",
        dest="execute",
        nargs="?",
        const=True,
        default=False,
        help="Executa o programa compilado (opcionalmente fornece argumentos)",
    )
    args = parser_args.parse_args()

    filename = args.arquivo_entrada
    debug_mode = args.debug

    if not os.path.exists(filename):
        print(f"{RED}Arquivo '{filename}' não encontrado.{RESET}")
        sys.exit(1)

    try:
        print(f"\n{CYAN}{'='*60}")
        print(f"Compilando: {filename}")
        print(f"{'='*60}{RESET}\n")

        # Lê o arquivo de entrada
        input_stream = FileStream(filename, encoding="utf-8")

        # Análise Léxica
        print(f"{YELLOW}[FASE 1] Análise Léxica{RESET}")
        lexer = LiteScriptLexer(input_stream)

        from antlr4.error.ErrorListener import ErrorListener

        class MyLexerErrorListener(ErrorListener):
            def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
                msg = str.split(str.replace(msg, r"\r\n", "\n"), "\n")[-1]
                raise Exception(
                    f"Erro léxico na linha {line}, coluna {column}:\n"
                    f"{get_line_snippet(input_stream, line)}\n"
                    f"{' ' * column}^"
                )

        lexer.removeErrorListeners()
        lexer.addErrorListener(MyLexerErrorListener())

        token_stream = CommonTokenStream(lexer)
        print(f"{GREEN}Análise léxica concluída{RESET}\n")

        # Análise Sintática
        print(f"{YELLOW}[FASE 2] Análise Sintática{RESET}")
        parser = LiteScriptParser(token_stream)
        parser.removeErrorListeners()

        class MyParserErrorListener(ErrorListener):
            def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
                msg = str.split(str.replace(msg, r"\r\n", "\n"), "\n")[-1]
                raise Exception(
                    f"Erro de sintaxe na linha {line}, coluna {column}:\n"
                    f"{get_line_snippet(input_stream, line)}\n"
                    f"{' ' * column}^"
                )

        parser.addErrorListener(MyParserErrorListener())

        tree = parser.prog()
        print(f"{GREEN}Análise sintática concluída{RESET}\n")

        # Discovery Phase
        print(f"{YELLOW}[FASE 3] Descoberta (Funções e Classes){RESET}")
        discovery_visitor = DiscoveryVisitor(debug_mode=debug_mode)
        discovery_success = discovery_visitor.visitProg(tree)

        if not discovery_success:
            print(f"{RED}Erros encontrados na fase de descoberta{RESET}")
            sys.exit(1)

        print(f"{GREEN}Descoberta concluída com sucesso{RESET}\n")

        # Análise Semântica
        print(f"{YELLOW}[FASE 4] Análise Semântica{RESET}")

        semantic_analyzer = SemanticAnalyzer(
            discovery_visitor.functions,
            discovery_visitor.classes,
            debug_mode=debug_mode,
        )
        semantic_success = semantic_analyzer.visitProg(tree)

        if semantic_success:
            print(f"{GREEN}Análise semântica concluída com sucesso{RESET}")

            if debug_mode:
                print(f"{CYAN}Funções encontradas:{RESET}")
                for _, func_proto in discovery_visitor.functions.items():
                    print(f"  • {func_proto}")

                if discovery_visitor.classes:
                    print(f"\n{CYAN}Classes encontradas:{RESET}")
                    for class_name, _ in discovery_visitor.classes.items():
                        print(f"  • {class_name}")
            print("")
            # Fase 5: Geração de Código (LLVM IR)
            try:
                print(f"{YELLOW}[FASE 5] Geração de Código (LLVM IR){RESET}")
                module = generate_ir(
                    tree,
                    discovery_visitor.functions,
                    discovery_visitor.classes,
                    debug=debug_mode,
                )
                print(f"{GREEN}Geração de IR concluída com sucesso{RESET}")
                # Emissão de IR se solicitado
                ir_path = None
                save_ir = False
                if args.ir:
                    save_ir = True
                    if isinstance(args.ir, str):
                        ir_path = args.ir
                    else:
                        dirname = os.path.dirname(filename)
                        base_filename = os.path.splitext(os.path.basename(filename))[0]
                        os.makedirs(os.path.join(dirname, "output"), exist_ok=True)
                        ir_path = os.path.join(dirname, "output", base_filename + ".ll")
                    with open(ir_path, "w", encoding="utf-8") as f:
                        f.write(str(module))
                    print(f"{CYAN}IR emitido em: {ir_path}{RESET}")
                print("")

                # Compilação para executável, requer clang
                if args.compile or args.execute:
                    if isinstance(args.compile, str):
                        exe_path = args.compile
                    else:
                        dirname = os.path.dirname(filename)
                        base_filename = os.path.splitext(os.path.basename(filename))[0]
                        os.makedirs(os.path.join(dirname, "output"), exist_ok=True)
                        exe_path = os.path.join(
                            dirname, "output", base_filename + ".exe"
                        )

                    if not save_ir:
                        # Escreve IR temporário
                        ir_path = os.path.splitext(filename)[0] + ".ll"
                        with open(ir_path, "w", encoding="utf-8") as f:
                            f.write(str(module))
                    # Invoca clang
                    import subprocess

                    try:
                        print(f"{YELLOW}[FASE 6] Compilação para .exe com clang{RESET}")
                        clang_cmd = [
                            "clang",
                            ir_path,
                            "-o",
                            exe_path,
                            "-llegacy_stdio_definitions",
                        ]
                        subprocess.run(clang_cmd, check=True)
                        print(
                            f"{GREEN}Compilação para .exe concluída com sucesso{RESET}"
                        )
                        print(f"{CYAN}Executável gerado em: {exe_path}{RESET}")
                        if not save_ir:
                            os.remove(ir_path)
                    except Exception as ce:
                        print(
                            f"{YELLOW}Falha ao invocar clang para gerar .exe: {ce}{RESET}"
                        )
                        sys.exit(1)
                if args.execute:
                    print(f"{YELLOW}[FASE 7] Execução do Programa{RESET}")
                    exec_args = []
                    if isinstance(args.execute, str):
                        exec_args = args.execute.split()
                    try:
                        # Encerrar execução sem exceção quando ctrl+c for pressionado

                        run_executable(exe_path, exec_args)
                        print(f"{GREEN}Execução concluída com sucesso{RESET}")
                    except Exception as ee:
                        print(f"{YELLOW}Falha ao executar o programa: {ee}{RESET}")
                        sys.exit(1)

            except Exception as ge:
                import traceback

                print(f"{YELLOW}Falha na geração de IR: {ge}{RESET}")
                if debug_mode:
                    traceback.print_exc()
                sys.exit(1)

        else:
            print(f"{RED}{'='*60}")
            print(
                f"[ERRO] Análise semântica falhou com {semantic_analyzer.error_count} erro(s)"
            )
            print(f"{'='*60}{RESET}\n")
            sys.exit(1)

    except Exception as e:
        print(f"\n{RED}[ERRO]: {e}{RESET}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
