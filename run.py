"""Setup + execução do snippet api-rest-get em um único comando.

Cria o virtualenv (``.venv``) se ainda não existir, instala as dependências
listadas em ``requirements.txt`` e executa ``api_client.py`` usando o
interpretador Python do próprio venv.

Não depende de ativação de shell, de ``&&`` nem de permissões de execução
do PowerShell. Funciona em Windows, Linux e macOS com o mesmo comando::

    python run.py
"""

from __future__ import annotations

import argparse
import os
import subprocess  # nosec B404 - bootstrap local cria .venv e roda o alvo
import sys
from pathlib import Path

VENV_DIR = Path(".venv")
REQUIREMENTS = Path("requirements.txt")
TARGET_SCRIPT = Path("api_client.py")


def _venv_python(venv_dir: Path) -> Path:
    """Retorna o caminho do interpretador Python dentro do venv.

    Args:
        venv_dir: Diretório onde o virtualenv foi (ou será) criado.

    Returns:
        Caminho absoluto/relativo para o ``python`` do venv, escolhendo
        ``Scripts/python.exe`` no Windows e ``bin/python`` no POSIX.
    """
    if os.name == "nt":
        return venv_dir / "Scripts" / "python.exe"
    return venv_dir / "bin" / "python"


def _ensure_venv(verbose: bool = False) -> Path:
    """Cria o virtualenv se ainda não existir.

    Args:
        verbose: Se ``True``, imprime o caminho do venv criado.

    Returns:
        Caminho do diretório do venv (``.venv``).

    Raises:
        subprocess.CalledProcessError: Se ``python -m venv`` falhar.
    """
    if VENV_DIR.exists():
        if verbose:
            print(f"[setup] venv já existe em {VENV_DIR}/")
        return VENV_DIR

    if verbose:
        print(f"[setup] criando venv em {VENV_DIR}/ ...")
    subprocess.check_call([sys.executable, "-m", "venv", str(VENV_DIR)])  # nosec B603 - args fixos
    return VENV_DIR


def _install_requirements(py: Path, verbose: bool = False) -> None:
    """Instala ``requirements.txt`` no interpretador do venv.

    Args:
        py: Caminho do Python do venv onde as dependências serão instaladas.
        verbose: Se ``True``, mostra o progresso do ``pip install``.

    Raises:
        subprocess.CalledProcessError: Se ``pip install`` falhar.
    """
    if not REQUIREMENTS.exists():
        if verbose:
            print(f"[setup] aviso: {REQUIREMENTS} não encontrado, pulando pip install")
        return

    if verbose:
        print(f"[setup] instalando dependências de {REQUIREMENTS} ...")

    cmd = [str(py), "-m", "pip", "install", "-q", "-r", str(REQUIREMENTS)]
    subprocess.check_call(cmd)  # nosec B603 - args fixos do bootstrap


def _run_target(py: Path) -> None:
    """Executa o snippet alvo usando o interpretador do venv.

    Args:
        py: Caminho do Python do venv.

    Raises:
        FileNotFoundError: Se ``api_client.py`` não existir no diretório atual.
        subprocess.CalledProcessError: Se o script alvo retornar código != 0.
    """
    if not TARGET_SCRIPT.exists():
        raise FileNotFoundError(f"{TARGET_SCRIPT} não encontrado no diretório atual")

    print(f"[run] executando {TARGET_SCRIPT} ...\n")
    subprocess.check_call([str(py), str(TARGET_SCRIPT)])  # nosec B603 - args fixos


def main() -> None:
    """Orquestra o fluxo: garantir venv -> instalar deps -> executar snippet.

    Raises:
        RuntimeError: Se o interpretador do venv não existir após a criação.
        subprocess.CalledProcessError: Repassado de qualquer etapa que falhar.
    """
    parser = argparse.ArgumentParser(
        description="Cria venv, instala requirements e roda api_client.py."
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Mostra o progresso de cada etapa do setup.",
    )
    args = parser.parse_args()

    venv_dir = _ensure_venv(verbose=args.verbose)
    py = _venv_python(venv_dir)

    if not py.exists():
        raise RuntimeError(f"interpretador do venv não encontrado em {py}")

    _install_requirements(py, verbose=args.verbose)
    _run_target(py)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        sys.exit(f"[erro] comando falhou com código {e.returncode}")
    except Exception as e:  # noqa: BLE001 (handler top-level do CLI)
        sys.exit(f"[erro] {e}")