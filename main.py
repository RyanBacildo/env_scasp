#!/usr/bin/env python3
"""
main.py - Ponto de entrada universal para execução do s(CASP) e verificação lógica.
Compatível com Linux, macOS e Windows.
"""

import argparse
import datetime
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
DEP_DIR = BASE_DIR / "dep"
SCASP_DIR = DEP_DIR / "scasp"
RESULTS_DIR = BASE_DIR / "results"
SRC_DIR = BASE_DIR / "src"
TESTS_DIR = BASE_DIR / "tests"
DEFAULT_BASE_FILE = SRC_DIR / "tlogical.pl"


def get_scasp_command():
    """
    Localiza o s(CASP) com prioridade:
    1. Binário local em dep/scasp/scasp(.exe)
    2. Binário no PATH do sistema ('scasp')
    3. Fallback: app do SWI-Prolog ('swipl scasp')
    """
    is_windows = platform.system().lower() == "windows"
    local_bin_name = "scasp.exe" if is_windows else "scasp"
    local_bin = SCASP_DIR / local_bin_name

    if local_bin.exists() and (is_windows or os.access(local_bin, os.X_OK)):
        return [str(local_bin)]

    # Procura no PATH
    path_bin = shutil.which("scasp") or (shutil.which("scasp.exe") if is_windows else None)
    if path_bin:
        return [path_bin]

    # Procura SWI-Prolog com sCASP pack
    swipl_bin = shutil.which("swipl") or (shutil.which("swipl.exe") if is_windows else None)
    if swipl_bin:
        return [swipl_bin, "scasp"]

    return None


def resolve_file_path(path_str: str) -> Path:
    """
    Resolve caminhos relativos ao diretório base ou tests.
    Tolera pequenas variações como t1_atendido vs t1_atendidos.
    """
    p = Path(path_str)
    if p.exists():
        return p

    p_base = BASE_DIR / path_str
    if p_base.exists():
        return p_base

    p_tests = TESTS_DIR / path_str
    if p_tests.exists():
        return p_tests

    # Tenta adicionar/remover 's' antes de '.pl'
    if path_str.endswith(".pl"):
        stem = path_str[:-3]
        alt1 = stem + "s.pl" if not stem.endswith("s") else stem[:-1] + ".pl"
        for candidate in [Path(alt1), BASE_DIR / alt1, TESTS_DIR / alt1]:
            if candidate.exists():
                return candidate

    return p_base


def run_single_query(scasp_cmd, args_list, base_file=DEFAULT_BASE_FILE, auto_base=True, save_result=True):
    """Executa o s(CASP) com os argumentos fornecidos e salva o resultado em results/."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    processed_args = []
    pl_files_detected = []
    flags = []

    for arg in args_list:
        if arg.startswith("-"):
            flags.append(arg)
        elif arg.endswith(".pl") or "/" in arg or "\\" in arg:
            resolved = resolve_file_path(arg)
            pl_files_detected.append(resolved)
        else:
            processed_args.append(arg)

    # Verifica se a base padrão precisa ser incluída
    final_files = []
    base_already_included = any(
        f.resolve() == base_file.resolve()
        or f.name in ["tlogical.pl", "demo.pl"]
        for f in pl_files_detected
        if f.exists()
    )

    if auto_base and base_file and base_file.exists() and not base_already_included:
        final_files.append(str(base_file))

    for f in pl_files_detected:
        final_files.append(str(f))

    # Monta comando completo
    full_cmd = scasp_cmd + flags + final_files + processed_args

    print(f"\n[EXEC] {' '.join(full_cmd)}\n")

    try:
        start_time = datetime.datetime.now()
        process = subprocess.run(
            full_cmd,
            cwd=BASE_DIR,
            text=True,
            capture_output=True,
        )
        end_time = datetime.datetime.now()
        duration = (end_time - start_time).total_seconds()

        output = process.stdout
        if process.stderr:
            output += "\n--- STDERR ---\n" + process.stderr

        # Exibe na saída padrão
        if process.stdout:
            print(process.stdout, end="")
        if process.stderr:
            print(process.stderr, file=sys.stderr, end="")

        # Salva em results/
        if save_result:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            # Determina o nome do arquivo com base no teste
            test_tag = "scasp_run"
            for f in pl_files_detected:
                if "tests" in str(f) or f.parent == TESTS_DIR:
                    test_tag = f.stem
                    break

            result_file = RESULTS_DIR / f"{test_tag}_{timestamp}.txt"
            with open(result_file, "w", encoding="utf-8") as rf:
                rf.write(f"Data/Hora: {datetime.datetime.now().isoformat()}\n")
                rf.write(f"Comando: {' '.join(full_cmd)}\n")
                rf.write(f"Tempo de Execução: {duration:.3f}s\n")
                rf.write(f"Código de Retorno: {process.returncode}\n")
                rf.write("=" * 60 + "\n\n")
                rf.write(output)

            print(f"\n[SALVO] Resultado salvo em: {result_file.relative_to(BASE_DIR)}")

        return process.returncode == 0
    except Exception as e:
        print(f"\n[ERRO] Falha ao executar: {e}", file=sys.stderr)
        return False


def run_all_tests(scasp_cmd, base_file=DEFAULT_BASE_FILE):
    """Executa todos os testes em tests/*.pl e gera um resumo."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    test_files = sorted(list(TESTS_DIR.glob("*.pl")))

    if not test_files:
        print("[ERRO] Nenhum arquivo de teste encontrado em tests/.")
        return

    print("=" * 65)
    print(f"Executando Suite de Testes ({len(test_files)} testes encontrados)")
    print(f"Base logica: {base_file.relative_to(BASE_DIR) if base_file.exists() else 'Nenhuma'}")
    print("=" * 65)

    summary_records = []
    success_count = 0

    for test_file in test_files:
        print(f"\n-------------------------------------------------------------")
        print(f"Teste: {test_file.name}")
        print(f"-------------------------------------------------------------")

        cmd = scasp_cmd + ["-s0", str(base_file), str(test_file)]
        start_time = datetime.datetime.now()
        proc = subprocess.run(cmd, cwd=BASE_DIR, text=True, capture_output=True)
        duration = (proc.end_time if hasattr(proc, "end_time") else datetime.datetime.now() - start_time).total_seconds()

        output = proc.stdout
        is_success = proc.returncode == 0 and "Answer" in output

        if is_success:
            status_str = "SUCESSO (Modelo Encontrado)"
            success_count += 1
            print(f"Resultado: {status_str} ({duration:.3f}s)")
        else:
            status_str = "FALHA / SEM MODELO" if proc.returncode == 0 else "ERRO DE EXECUCAO"
            print(f"Resultado: {status_str} ({duration:.3f}s)")

        # Salva o arquivo individual
        res_file = RESULTS_DIR / f"{test_file.stem}_result.txt"
        with open(res_file, "w", encoding="utf-8") as f:
            f.write(f"Teste: {test_file.name}\n")
            f.write(f"Data: {datetime.datetime.now().isoformat()}\n")
            f.write(f"Status: {status_str}\n")
            f.write(f"Tempo: {duration:.3f}s\n")
            f.write("=" * 60 + "\n\n")
            f.write(output)
            if proc.stderr:
                f.write("\n--- STDERR ---\n" + proc.stderr)

        summary_records.append((test_file.name, status_str, f"{duration:.3f}s", res_file.name))

    # Grava relatório resumo
    summary_path = RESULTS_DIR / "suite_summary.txt"
    with open(summary_path, "w", encoding="utf-8") as sf:
        sf.write("Resumo da Suíte de Testes s(CASP)\n")
        sf.write(f"Data: {datetime.datetime.now().isoformat()}\n")
        sf.write(f"Total de testes: {len(test_files)} | Sucessos: {success_count} | Falhas: {len(test_files) - success_count}\n")
        sf.write("=" * 65 + "\n")
        for name, status, dur, fname in summary_records:
            sf.write(f"{name:<25} | {status:<25} | {dur} | {fname}\n")

    print("\n" + "=" * 65)
    print(f"Fim dos Testes: {success_count}/{len(test_files)} com modelos estaveis encontrados.")
    print(f"Resumo salvo em: {summary_path.relative_to(BASE_DIR)}")
    print("=" * 65 + "\n")


def main():
    raw_args = sys.argv[1:]

    # Se chamado como "python main.py scasp ...", remove o "scasp" inicial
    if raw_args and raw_args[0].lower() == "scasp":
        raw_args = raw_args[1:]

    # Verifica ajuda
    if not raw_args or "--help" in raw_args or "-h" in raw_args:
        print("=" * 65)
        print("Uso do s(CASP) Runner (main.py):")
        print("=" * 65)
        print("1. Executar um teste específico:")
        print("   python main.py tests/t1_atendidos.pl -s0")
        print("   python main.py scasp tests/t1_atendido.pl -s0")
        print("\n2. Executar toda a suíte de testes:")
        print("   python main.py test")
        print("\n3. Executar arquivo arbitrário:")
        print("   python main.py src/tlogical.pl tests/t2_nao_conforme.pl -s0 --tree")
        print("\nOpções adicionais:")
        print("   --base <arquivo>    Especifica a base de regras (padrão: src/tlogical.pl)")
        print("   --no-base           Não inclui a base de regras automaticamente")
        print("   --no-save           Não salva o log em results/")
        print("=" * 65)
        return

    # Localiza o executável sCASP
    scasp_cmd = get_scasp_command()
    if not scasp_cmd:
        print("[ERRO] Executavel do s(CASP) nao encontrado!", file=sys.stderr)
        print("Execute primeiro o script de preparacao:", file=sys.stderr)
        print("   python bootstrap.py", file=sys.stderr)
        sys.exit(1)

    # Subcomando test
    if raw_args and raw_args[0].lower() == "test":
        run_all_tests(scasp_cmd)
        return

    # Parser de opções personalizadas
    base_file = DEFAULT_BASE_FILE
    auto_base = True
    save_result = True
    clean_args = []

    i = 0
    while i < len(raw_args):
        arg = raw_args[i]
        if arg == "--base" and i + 1 < len(raw_args):
            base_file = resolve_file_path(raw_args[i + 1])
            i += 2
        elif arg == "--no-base":
            auto_base = False
            i += 1
        elif arg == "--no-save":
            save_result = False
            i += 1
        else:
            clean_args.append(arg)
            i += 1

    run_single_query(
        scasp_cmd=scasp_cmd,
        args_list=clean_args,
        base_file=base_file,
        auto_base=auto_base,
        save_result=save_result,
    )


if __name__ == "__main__":
    main()
