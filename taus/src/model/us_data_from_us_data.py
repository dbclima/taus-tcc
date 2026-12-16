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
# Bibliotecas Instaladas
import numpy as np

# Bibliotecas Locais
from . import UsData, Eixo
from ..shared import (
    AxisType,
)


class UsDataFromUsData:
    """Factory que cria objets UsData com base em outros UsDatas, redefinindo
       os limites do eixo z."""

    def __init__(self):
        raise SyntaxError(
            "Essa classe é estática e não deve ser inicializada.")

    @classmethod
    def create(cls, us_data: UsData, z_i: float, z_f: float) -> UsData:
        """
        Cria um objeto UsData com base em outro UsData, redefinindo os limites
        do eixo z.

        Parameters
        ----------
        - us_data : UsData
            - Objeto UsData instanciado anteriormente.
        - z_i: float
            - Limite inferior (inicio) do eixo z
        - z_f: float
            - Limite superior (final) do eixo z

        Returns
        -------
        - UsData
            - Novo objeto UsData com os limites em z ajustados.

        Examples
        --------
        >>> UsDataFromUsData.create(old_us_data, 0.1, 0.5)
        [UsData Object]
        """
        idx_z_i = np.argmin(np.abs(us_data.get_z_axis() - z_i))
        idx_z_f = np.argmin(np.abs(us_data.get_z_axis() - z_f))

        amplitudes_cortadas = us_data.amplitude[:, :, idx_z_i: idx_z_f]

        eixo_z_original = us_data.axis[AxisType.Z]
        eixo_z_cortado = Eixo(eixo_z_original.offset + z_i,
                              idx_z_f - idx_z_i, eixo_z_original.step_size)

        dicionario_eixos = {
            AxisType.X: us_data.axis[AxisType.X],
            AxisType.Y: us_data.axis[AxisType.Y],
            AxisType.Z: eixo_z_cortado,
        }

        gates = us_data.gates.copy()

        novo_us_data = UsData(
            amplitudes_cortadas,
            dicionario_eixos,
            gates,
            us_data.velocidade_mps,
            us_data.unidade_eixo_z,
            us_data.unidade_amplitude_ascan
        )

        return novo_us_data
