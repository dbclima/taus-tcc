"""
Módulo `path_manager.py` que abstrai os caminhos importantes para pastas de
persistência de dados na interface.

Classes
---------
- PathManager
    - Classe encarregada de definir os caminhos de persistência da interface.

Notes
-----
Este módulo implementa a classe que abstrai elementos como a organização de
arquivo no sistema operacinal para que as demais funcionalidades do software
não precisem se preocupar com o caminho onde salvar informações de
persistência.
"""

# Bibliotecas Padrão
import sys
from pathlib import Path
from typing import Optional

# Bibliotecas Locais
from ..shared import APP_NAME


class PathManager:
    """
        Classe encarregada de identificar definir os caminhos de persistência
        da interface com base no Sistema Operacional.
    """

    __slots__ = [
        "pasta_local",
        "path_contexto"
    ]

    def __init__(self):
        self.path_contexto = None
        self._definir_pasta_local()

    def get_pasta_local(self) -> Path:
        r"""
        Retorna o caminho da pasta de persistência da aplicação.

        Returns
        -------
        - Path
            Objeto Path do caminho da pasta de persistência

        Examples
        --------
        >>> path_manager = PathManager()
        >>> path_manager.get_pasta_local()
        C:\Users\<nome-usuario>\AppData\Local\UST
        """
        return self.pasta_local

    def contexto_existe(self) -> bool:
        """
        Verifica se existe algum contexto salvo no computador do usuário.

        Returns
        -------
        - bool
            booleano relativo à existência de um contexto anterior salvo.

        Examples
        --------
        >>> path_manager = PathManager()
        >>> path_manager.contexto_existe()
        True
        """
        for arquivo in self.pasta_local.iterdir():
            if arquivo.name.endswith(".ust"):
                self.path_contexto = arquivo
                return True

        return False

    def get_path_contexto(self) -> Optional[Path]:
        r"""
        Retorna o Path do contexto salvo no computador do usuário caso exista.

        Returns
        -------
        - Optional[Path]
            - Objeto Path do caminho do contexto da aplicação atual.
              Retorna None caso não exista contexto salvo.

        Examples
        --------
        >>> path_manager = PathManager()
        >>> path_manager.get_path_contexto()
        C:\Users\<nome-usuario>\AppData\Local\UST\contexto.ust
        """
        return self.path_contexto

    def delete_contexto(self) -> None:
        """
        Exclui o contexto salvo no computador do usuário

        Returns
        -------
        - None

        Examples
        --------
        >>> path_manager = PathManager()
        >>> path_manager.delete_contexto()
        None
        """
        if self.path_contexto is None:
            return None

        self.path_contexto.unlink()

    def _definir_pasta_local(self) -> None:
        r"""
        Define Path da pasta local de armazenamento de contextos da interface.

        Verifica o Sistema operacional para determinar o caminho correto da
        pasta. No caso de sistemas Windows:
        `C:\User\<nome-usuario>\AppData\Local\UST`. No caso de sistemas
        Linux: `~/.config/UST`

        Returns
        -------
        - None
        """
        if (sys.platform == "win32"):
            self.pasta_local = Path().home() / "AppData/Local" / APP_NAME.upper()

        elif (sys.platform == "linux"):
            self.pasta_local = Path().home() / ".config" / APP_NAME.upper()

        elif sys.platform == "darwin":
            self.pasta_local = (Path.home() / "Library" / "Application Support" / APP_NAME.upper())

        else:
            raise OSError("Sistema Operacional nao suportado")

        if not self.pasta_local.exists():
            self.pasta_local.mkdir(parents=True)

        return None
