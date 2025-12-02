"""Script para executar todos os arquivos .exe em tests/output/"""

import os
import sys
import subprocess

# Cores
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"


def execute_all_tests():
    output_dir = os.path.join("tests", "output")

    if not os.path.exists(output_dir):
        print(f"{RED}Diretório 'tests/output/' não encontrado{RESET}")
        return

    # Lista todos os arquivos .exe
    exe_files = [f for f in os.listdir(output_dir) if f.endswith(".exe")]
    exe_files.sort()

    if not exe_files:
        print(f"{YELLOW}Nenhum arquivo .exe encontrado em tests/output/{RESET}")
        return

    print(f"\n{CYAN}{'='*70}")
    print(f"Executando {len(exe_files)} arquivo(s) de teste")
    print(f"{'='*70}{RESET}\n")

    successful = []
    failed = []

    for exe_file in exe_files:
        filepath = os.path.join(output_dir, exe_file)
        print(f"{YELLOW}► Executando: {exe_file}{RESET}")

        try:
            result = subprocess.run(
                [filepath],
                text=True,
                timeout=10,
            )

            if result.returncode == 0:
                print(f"{GREEN}  ✓ Sucesso{RESET}\n")
                successful.append(exe_file)
            else:
                print(f"{RED}  ✗ Falhou{RESET}")
                if result.stderr:
                    print(f"{RED}  Erro: {result.stderr.strip()}{RESET}")
                print()
                failed.append(exe_file)

        except subprocess.TimeoutExpired:
            print(f"{RED}  ✗ Timeout{RESET}\n")

    # Resumo
    print(f"\n{CYAN}{'='*70}")
    print(f"Resumo da Execução dos Testes")
    print(f"{'='*70}{RESET}\n")
    print(f"{GREEN}Total de Sucessos: {len(successful)}{RESET}")
    print(f"{RED}Total de Falhas: {len(failed)}{RESET}\n")

    if successful:
        print(f"{GREEN}Arquivos Executados com Sucesso:{RESET}")
        for s in successful:
            print(f"  - {s}")
        print()

    if failed:
        print(f"{RED}Arquivos que Falharam na Execução:{RESET}")
        for f in failed:
            print(f"  - {f}")
        print()


if __name__ == "__main__":
    execute_all_tests()
