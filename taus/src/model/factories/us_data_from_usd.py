"""
Módulo `us_data_from_us_data.py` responsável por criar instâncias de objetos
`UsData` a partir de cópias de objetos `UsData` já existentes.

Classes
---------
- UsDataFromUsData
    - Cria e retorna uma instância de UsData com base em outra instância de
      `UsData`

Notes
-----
Este módulo implementa o padrão de projeto *Factory Method*, permitindo
flexibilidade na criação de objetos sem expor diretamente seus construtores.
"""
# Bibliotecas Padrão
from pathlib import Path
import pickle as pkl

# Bibliotecas Instaladas
import numpy as np

# Bibliotecas Locais
from .. import UsData, Eixo
from ...shared import (
    AxisType,
)


class UsDataFromUsd:
    """Factory que cria objets UsData com base em outros UsDatas, redefinindo
       os limites do eixo z."""

    def __init__(self):
        raise SyntaxError(
            "Essa classe é estática e não deve ser inicializada.")

    @classmethod
    def create(cls, caminho_arquivo: Path) -> UsData:
        """
        Descrição Breve

        Parameters
        ----------
        - caminho_arquivo: Path
            - Caminho pkl para abrir um usdata

        Returns
        -------
        - UsData
            - Novo objeto UsData com os limites em z ajustados.

        Examples
        --------
        >>> UsDataFromUsData.create(old_us_data, 0.1, 0.5)
        [UsData Object]
        """

        assert caminho_arquivo.exists(), "Caminho não existe"

        with open(caminho_arquivo, "rb") as fp:
            file_context = pkl.load(fp)

        return file_context
