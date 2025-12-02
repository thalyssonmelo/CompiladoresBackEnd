"""Script para compilar todos os arquivos .lts em tests/"""

import os
import sys
import subprocess
import argparse

# Cores
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"


def compile_all_tests():
    parser_args = argparse.ArgumentParser(
        description="Compilador LiteScript - Análise léxica, sintática e semântica"
    )
    parser_args.add_argument(
        "-i",
        "--ir",
        action="store_true",
        help="Emite LLVM IR para os arquivos de teste",
    )
    parser_args.add_argument(
        "-c", "--compile", action="store_true", help="Compila os arquivos de teste"
    )
    args = parser_args.parse_args()

    tests_dir = "tests"

    if not os.path.exists(tests_dir):
        print(f"{RED}Diretório 'tests/' não encontrado{RESET}")
        return

    # Lista todos os arquivos .lts
    test_files = [f for f in os.listdir(tests_dir) if f.endswith(".lts")]
    test_files.sort()

    if not test_files:
        print(f"{YELLOW}Nenhum arquivo .lts encontrado em tests/{RESET}")
        return

    print(f"\n{CYAN}{'='*70}")
    print(f"Compilando {len(test_files)} arquivo(s) de teste")
    print(f"{'='*70}{RESET}\n")

    successful = []
    failed = []

    for test_file in test_files:
        filepath = os.path.join(tests_dir, test_file)
        print(f"{YELLOW}► Compilando: {test_file}{RESET}")

        try:
            arg_list = []
            if args.compile:
                arg_list.append("-c")
            if args.ir:
                arg_list.append("-i")
            result = subprocess.run(
                ["python", "compiler.py", filepath] + arg_list,
                capture_output=True,
                text=True,
                timeout=10,
            )

            if result.returncode == 0:
                print(f"{GREEN}  ✓ Sucesso{RESET}\n")
                successful.append(test_file)
            else:
                print(f"{RED}  ✗ Falhou{RESET}")
                if result.stderr:
                    print(f"{RED}  Erro: {result.stderr.strip()}{RESET}")
                print()
                failed.append(test_file)

        except subprocess.TimeoutExpired:
            print(f"{RED}  ✗ Timeout{RESET}\n")
            failed.append(test_file)
        except Exception as e:
            print(f"{RED}  ✗ Erro: {e}{RESET}\n")
            failed.append(test_file)

    # Resumo
    print(f"\n{CYAN}{'='*70}")
    print("RESUMO DA COMPILAÇÃO")
    print(f"{'='*70}{RESET}\n")

    print(f"{GREEN}Sucesso: {len(successful)}/{len(test_files)}{RESET}")
    for f in successful:
        print(f"  ✓ {f}")

    if failed:
        print(f"\n{RED}Falhas: {len(failed)}/{len(test_files)}{RESET}")
        for f in failed:
            print(f"  ✗ {f}")

    print(f"\n{CYAN}{'='*70}{RESET}\n")

    return len(failed) == 0


if __name__ == "__main__":
    success = compile_all_tests()
    sys.exit(0 if success else 1)
