#!/usr/bin/env python3
"""
bootstrap.py - Script de preparacao e configuracao do ambiente s(CASP).
Prepara dependencias, registra o pacote no SWI-Prolog e compila o s(CASP)
em qualquer sistema operacional (Linux, macOS, Windows).
"""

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

SCASP_REPO_URL = "https://github.com/SWI-Prolog/sCASP.git"


def log_info(msg: str):
    print(f"[\033[94mINFO\033[0m] {msg}")


def log_success(msg: str):
    print(f"[\033[92mSUCESSO\033[0m] {msg}")


def log_warn(msg: str):
    print(f"[\033[93mAVISO\033[0m] {msg}")


def log_error(msg: str):
    print(f"[\033[91mERRO\033[0m] {msg}")


def run_cmd(cmd, cwd=None):
    """Executa um comando e retorna True se bem-sucedido."""
    log_info(f"Executando: {' '.join(str(c) for c in cmd)}")
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            check=True,
            text=True,
            capture_output=True,
        )
        if result.stdout.strip():
            print(result.stdout.strip())
        return True, result.stdout
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        stderr_msg = e.stderr if hasattr(e, "stderr") and e.stderr else str(e)
        log_error(f"Falha ao executar comando: {stderr_msg.strip()}")
        return False, stderr_msg


def check_swipl():
    """Verifica se o SWI-Prolog esta instalado e acessivel no PATH."""
    swipl_bin = shutil.which("swipl") or shutil.which("swipl.exe")
    if not swipl_bin:
        return False, None

    try:
        res = subprocess.run([swipl_bin, "--version"], capture_output=True, text=True, check=True)
        version_str = res.stdout.strip()
        return True, version_str
    except Exception:
        return True, "Versao desconhecida"


def print_swipl_instructions():
    """Exibe instrucoes de instalacao do SWI-Prolog de acordo com o SO."""
    system = platform.system().lower()
    print("\n" + "=" * 65)
    print("[ERRO] SWI-Prolog nao foi encontrado no PATH do sistema.")
    print("O s(CASP) necessita do SWI-Prolog (versao 8.4 ou superior).")
    print("=" * 65)
    print("Instrucoes de instalacao para o seu sistema operacional:")

    if system == "windows":
        print("  - Opcao 1 (Winget):     winget install SWI-Prolog.SWI-Prolog")
        print("  - Opcao 2 (Chocolatey): choco install swi-prolog")
        print("  - Opcao 3 (Scoop):      scoop install swi-prolog")
        print("  - Opcao 4 (Download):   https://www.swi-prolog.org/download/stable")
    elif system == "darwin":  # macOS
        print("  - Homebrew:             brew install swi-prolog")
        print("  - MacPorts:             sudo port install swi-prolog")
    elif system == "linux":
        print("  - Ubuntu/Debian:        sudo apt update && sudo apt install swi-prolog")
        print("  - Fedora:               sudo dnf install pl")
        print("  - Arch Linux:           sudo pacman -S swi-prolog")
        print("  - openSUSE:             sudo zypper install swipl")
        print("  - NixOS:                nix-env -iA nixpkgs.swiProlog (ou adicione swiProlog)")
    else:
        print("  - Site Oficial:         https://www.swi-prolog.org/download/stable")

    print("\nApos instalar, certifique-se de que 'swipl' esteja no PATH do terminal.")
    print("=" * 65 + "\n")


def ensure_scasp_source():
    """Garante que o codigo-fonte do s(CASP) esta presente em dep/scasp."""
    main_prolog = SCASP_DIR / "prolog" / "scasp" / "main.pl"
    if main_prolog.exists():
        log_success(f"Codigo-fonte do s(CASP) localizado em: {SCASP_DIR}")
        return True

    log_warn(f"Codigo-fonte nao encontrado em {SCASP_DIR}.")
    log_info(f"Tentando clonar o repositorio s(CASP) de {SCASP_REPO_URL}...")

    git_bin = shutil.which("git")
    if not git_bin:
        log_error("Git nao esta instalado para clonar o repositorio automaticamente.")
        print(f"Por favor, clone manualmente: git clone {SCASP_REPO_URL} {SCASP_DIR}")
        return False

    DEP_DIR.mkdir(parents=True, exist_ok=True)
    success, _ = run_cmd([git_bin, "clone", "--depth", "1", SCASP_REPO_URL, str(SCASP_DIR)])
    if success and main_prolog.exists():
        log_success("Repositorio s(CASP) clonado com sucesso!")
        return True
    else:
        log_error("Falha ao clonar o repositorio do s(CASP).")
        return False


def get_swipl_pack_dir():
    """Consulta o SWI-Prolog para obter o diretorio padrao de packs do usuario."""
    swipl_bin = shutil.which("swipl") or shutil.which("swipl.exe")
    if not swipl_bin:
        return None

    query = (
        "catch((absolute_file_name(pack(.), Dir, [file_type(directory), access(write)]), "
        "writeln(Dir)), _, "
        "(catch((absolute_file_name(user_app_data('swi-prolog/pack'), Dir), writeln(Dir)), _, halt(1)))), halt."
    )
    try:
        res = subprocess.run([swipl_bin, "-g", query], capture_output=True, text=True, check=True)
        dir_str = res.stdout.strip().splitlines()[-1].strip()
        if dir_str:
            return Path(dir_str)
    except Exception:
        pass

    system = platform.system().lower()
    home = Path.home()
    if system == "windows":
        appdata = os.environ.get("APPDATA")
        base = Path(appdata) if appdata else home / "AppData" / "Roaming"
        return base / "swi-prolog" / "pack"
    elif system == "darwin":
        return home / "Library" / "Application Support" / "swi-prolog" / "pack"
    else:
        return home / ".local" / "share" / "swi-prolog" / "pack"


def install_scasp_pack():
    """Registra o s(CASP) como pacote (pack) dentro do SWI-Prolog."""
    log_info("Configurando o pacote s(CASP) no SWI-Prolog...")
    pack_base_dir = get_swipl_pack_dir()
    if not pack_base_dir:
        log_error("Nao foi possivel determinar o diretorio de pacotes do SWI-Prolog.")
        return False

    pack_base_dir.mkdir(parents=True, exist_ok=True)
    target_link = pack_base_dir / "scasp"

    is_windows = platform.system().lower() == "windows"

    if target_link.exists() or target_link.is_symlink():
        if target_link.is_symlink():
            try:
                resolved = target_link.resolve()
                if resolved == SCASP_DIR.resolve():
                    log_success(f"Pacote s(CASP) ja vinculado em: {target_link}")
                    return True
            except Exception:
                pass
        try:
            if target_link.is_symlink() or target_link.is_file():
                target_link.unlink()
            elif target_link.is_dir():
                shutil.rmtree(target_link)
        except Exception as e:
            log_warn(f"Nao foi possivel limpar registro anterior do pacote: {e}")

    try:
        target_link.symlink_to(SCASP_DIR, target_is_directory=True)
        log_success(f"Pacote s(CASP) registrado via link simbolico em: {target_link}")
        return True
    except (OSError, NotImplementedError):
        if is_windows:
            try:
                log_info(f"Copiando pacote para diretorio de packs: {target_link}...")
                shutil.copytree(SCASP_DIR, target_link)
                log_success(f"Pacote s(CASP) copiado com sucesso para: {target_link}")
                return True
            except Exception as e:
                log_error(f"Falha ao copiar pacote no Windows: {e}")
                return False
        log_error("Falha ao criar link simbolico para o pacote s(CASP).")
        return False


def get_scasp_binary_path():
    """Retorna o caminho esperado do executavel scasp no projeto."""
    is_windows = platform.system().lower() == "windows"
    exe_name = "scasp.exe" if is_windows else "scasp"
    return SCASP_DIR / exe_name


def build_scasp():
    """Compila o binario standalone do scasp a partir do codigo Prolog."""
    scasp_bin = get_scasp_binary_path()
    if scasp_bin.exists() and os.access(scasp_bin, os.X_OK):
        log_success(f"Binario compilado do s(CASP) ja existe: {scasp_bin}")
        return True

    log_info("Compilando o executavel standalone do s(CASP)...")
    swipl_bin = shutil.which("swipl") or shutil.which("swipl.exe")
    if not swipl_bin:
        log_error("SWI-Prolog nao encontrado para compilacao.")
        return False

    is_windows = platform.system().lower() == "windows"
    target_name = "scasp.exe" if is_windows else "scasp"

    compile_cmd = [
        swipl_bin,
        "--no-pce",
        "--undefined=error",
        "-O",
        "-o",
        target_name,
        "-c",
        "prolog/scasp/main.pl",
    ]

    success, _ = run_cmd(compile_cmd, cwd=SCASP_DIR)

    if not success and not is_windows:
        make_bin = shutil.which("make")
        if make_bin:
            log_info("Tentando compilar usando make...")
            success, _ = run_cmd([make_bin], cwd=SCASP_DIR)

    if scasp_bin.exists():
        if not is_windows:
            try:
                os.chmod(scasp_bin, 0o755)
            except Exception:
                pass
        log_success(f"s(CASP) compilado com sucesso em: {scasp_bin}")
        return True

    log_error("A compilacao do s(CASP) nao gerou o executavel esperado.")
    return False


def setup_path_symlink():
    """
    Disponibiliza o comando 'scasp' no sistema:
    1. Procura diretorios gravaveis que ja estejam no PATH do usuario.
    2. Garante o link em ~/.local/bin/scasp.
    3. Se ~/.local/bin nao estiver no PATH, inclui a exportacao no ~/.bashrc e ~/.profile.
    """
    if platform.system().lower() == "windows":
        return

    scasp_bin = get_scasp_binary_path()
    if not scasp_bin.exists():
        return

    created_in_path = False
    path_dirs = os.environ.get("PATH", "").split(os.pathsep)

    # 1. Procura diretorio que ja esteja no PATH e seja gravavel pelo usuario
    for d_str in path_dirs:
        d = Path(d_str).expanduser()
        if d.is_dir() and os.access(d, os.W_OK):
            target = d / "scasp"
            try:
                if target.exists() or target.is_symlink():
                    target.unlink()
                target.symlink_to(scasp_bin)
                log_success(f"Comando 'scasp' disponibilizado no PATH em: {target}")
                created_in_path = True
                break
            except Exception:
                pass

    # 2. Garante o link padrao em ~/.local/bin
    user_bin = Path.home() / ".local" / "bin"
    try:
        user_bin.mkdir(parents=True, exist_ok=True)
        local_target = user_bin / "scasp"
        if local_target.exists() or local_target.is_symlink():
            local_target.unlink()
        local_target.symlink_to(scasp_bin)
        if not created_in_path:
            log_success(f"Link de 'scasp' criado em: {local_target}")
    except Exception as e:
        log_warn(f"Nao foi possivel vincular scasp em ~/.local/bin: {e}")

    # 3. Se ~/.local/bin nao estiver no PATH, adiciona ao ~/.bashrc e ~/.profile
    user_bin_str = str(user_bin)
    if user_bin_str not in path_dirs and str(Path("~/.local/bin").expanduser()) not in path_dirs:
        export_line = '\n# Adicionado pelo bootstrap s(CASP)\nexport PATH="$HOME/.local/bin:$PATH"\n'
        for rc_file_name in [".bashrc", ".profile"]:
            rc_file = Path.home() / rc_file_name
            try:
                content = rc_file.read_text(encoding="utf-8") if rc_file.exists() else ""
                if ".local/bin" not in content:
                    with open(rc_file, "a", encoding="utf-8") as f:
                        f.write(export_line)
                    log_info(f"Variavel PATH configurada em {rc_file.name} para incluir ~/.local/bin.")
            except Exception:
                pass


def test_installation():
    """Valida a instalacao tanto do binario standalone quanto do modulo Prolog."""
    swipl_bin = shutil.which("swipl") or shutil.which("swipl.exe")
    scasp_bin = get_scasp_binary_path()
    all_ok = True

    # 1. Teste do binario standalone (caminho local)
    if scasp_bin.exists():
        try:
            res = subprocess.run([str(scasp_bin), "--version"], capture_output=True, text=True, check=True)
            version_output = res.stdout.strip() or res.stderr.strip()
            log_success(f"Teste do binario standalone compilado: {version_output}")
        except Exception as e:
            log_warn(f"Falha ao verificar versao do executavel scasp: {e}")
            all_ok = False
    else:
        log_error("Binario executavel do s(CASP) nao encontrado.")
        all_ok = False

    # 2. Teste do comando 'scasp' no PATH global
    resolved_scasp = shutil.which("scasp")
    if resolved_scasp:
        try:
            res = subprocess.run([resolved_scasp, "--version"], capture_output=True, text=True, check=True)
            version_output = res.stdout.strip() or res.stderr.strip()
            log_success(f"Comando 'scasp' no PATH ativo ({resolved_scasp}): {version_output}")
        except Exception as e:
            log_warn(f"Comando 'scasp' no PATH falhou: {e}")
    else:
        log_warn("O comando 'scasp' estara disponivel globalmente apos recarregar o shell (source ~/.bashrc).")

    # 3. Teste da biblioteca library(scasp) no SWI-Prolog
    if swipl_bin:
        try:
            subprocess.run(
                [swipl_bin, "-g", "use_module(library(scasp)), halt."],
                capture_output=True,
                text=True,
                check=True,
            )
            log_success("Teste do modulo Prolog 'library(scasp)' concluido com sucesso!")
        except subprocess.CalledProcessError as e:
            err = e.stderr.strip() if e.stderr else str(e)
            log_error(f"Falha ao carregar library(scasp) no SWI-Prolog: {err}")
            all_ok = False

    return all_ok


def main():
    print("=" * 65)
    print("Bootstrap do Ambiente s(CASP) (Universal / Portavel)")
    print("=" * 65)

    # 1. Cria diretorios essenciais
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    SRC_DIR.mkdir(parents=True, exist_ok=True)
    TESTS_DIR.mkdir(parents=True, exist_ok=True)

    # 2. Verifica SWI-Prolog
    ok, swipl_version = check_swipl()
    if not ok:
        print_swipl_instructions()
        sys.exit(1)
    log_success(f"SWI-Prolog encontrado: {swipl_version}")

    # 3. Garante o codigo fonte de dep/scasp
    if not ensure_scasp_source():
        sys.exit(1)

    # 4. Registra o s(CASP) como pacote no SWI-Prolog
    if not install_scasp_pack():
        sys.exit(1)

    # 5. Compila o binario standalone
    if not build_scasp():
        sys.exit(1)

    # 6. Expor scasp no PATH e ~/.local/bin
    setup_path_symlink()

    # 7. Testa o executavel e o modulo
    if not test_installation():
        log_warn("A instalacao foi concluida, mas um dos autotestes reportou alertas.")
    else:
        print("\n" + "=" * 65)
        log_success("Ambiente preparado com sucesso!")
        print("Tanto o comando standalone quanto a biblioteca library(scasp) estao prontos.")
        print("\nFormas de uso disponiveis agora:")
        print("  1. Comando direto:       scasp tests/t1_atendido.pl -s0")
        print("  2. Runner do projeto:    python3 main.py tests/t1_atendido.pl -s0")
        print("  3. Suíte de testes:      python3 main.py test")
        print("  4. SWI-Prolog:           swipl scasp tests/t1_atendido.pl")
        print("  5. Biblioteca Prolog:    swipl -g 'use_module(library(scasp)).'")
        print("=" * 65 + "\n")


if __name__ == "__main__":
    main()
