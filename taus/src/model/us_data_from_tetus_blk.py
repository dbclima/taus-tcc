"""
Módulo `us_data_from_blk.py` responsável por criar instâncias de objetos
`UsData` com base em arquivos `blk`.

Classes
---------

- UsDataFromBlkOdo
    - Cria e retorna uma instância de UsData considerando um arquivo `.blk`
      de entrada emitido pela familia de eletrônicas da IntegralIMI.

Notes
-----
Este módulo implementa o padrão de projeto *Factory Method*, permitindo
flexibilidade na criação de objetos sem expor diretamente seus construtores.
"""
# Bibliotecas Padrão
from pathlib import Path
import xml.etree.ElementTree as ET
from dataclasses import dataclass

# Bibliotecas Instaladas
import numpy as np
from numpy.typing import NDArray
import pandas as pd

from ...PyBlk import PigData
from ..shared import (
        DFT_ASCAN_AMPLITUDE,
        DFT_Z_AXIS_UNIT,
        DEFAULT_CENTRO_VEICULO,
        AxisType,
        GateType,
        )

# Bibliotecas Locais
from . import Eixo, Gate, UsData


class UsDataFromBlkOdo:
    """Factory que cria objetos UsData com base em arquivos de inspeção blk,
       emitidos pelas ferramentas de ultrassom da IntegralIMI."""

    def __init__(self):
        raise SyntaxError(
                "Essa classe é estática e não deve ser inicializada." +
                " Use o método UsDataFromBlkOdo.create()"
                )

    @classmethod
    def _tratar_amostra(
            cls,
            param,
            amostra: PigData.Sample
            ) -> None:

        lista_data, lista_odo, lista_ts = param
        lista_data.append(amostra.data[0][0].copy())
        lista_odo.append(amostra.odometer.copy())
        lista_ts.append(amostra.ts)

    @classmethod
    def _get_blk_data(
            cls,
            caminho_arquivo: Path,
            ) -> tuple[NDArray[np.int32], NDArray[np.int32], NDArray[np.float32]]:

        lista_data = []
        lista_odo = []
        lista_ts = []
        parametros = [lista_data, lista_odo, lista_ts]


        unpacker_settings = {
                "UnpackerType10": {
                    "disable_rawdata": True
                    }
                }

        reader = PigData.BlkReader(
                cls._tratar_amostra,
                parametros,
                PigData.BlkReader.GET_US_ASCAN
                )

        reader.process_from_file(str(caminho_arquivo))

        return np.array(lista_data, dtype=np.int32), np.array(lista_odo, dtype=np.int32), np.array(lista_ts, dtype=np.float32)

    @classmethod
    def _get_ck_data(
            cls,
            caminho_arquivo_ck: Path | str
            ) -> dict[str, float]:

        dicionario_resposta: dict[str, float] = {}

        tree = ET.parse(caminho_arquivo_ck)
        root = tree.getroot()

        for item in root:
            if item.attrib["name"] == "toolDiameterValueMM":
                for elemento in item:
                    distancia = float(elemento.text)
                    dicionario_resposta["toolDiameterValueMM"] = distancia
                    break

            elif item.attrib["name"] == "odometerDiameter":
                for elemento in item:
                    distancia = float(elemento.text)
                    dicionario_resposta["odometerDiameter"] = distancia
                    break

            elif item.attrib["name"] == "odometerPulses":
                for elemento in item:
                    distancia = float(elemento.text)
                    dicionario_resposta["odometerPulses"] = distancia
                    break

        return dicionario_resposta

    @classmethod
    def _ajustar_array_odometro(cls,
                                odo: np.ndarray,
                                tempo_s: np.ndarray,
                                idx=(0, 1),
                                mm_por_pulso: float | None = None,
                                janela: int = 120,
                                lim_escorrega: float = 0.5,
                                v_min_pulsos_s: float = 5.0
                            ) -> np.ndarray:

        """Funde dois odômetros num só. Retorna [linha]: em pulsos (mm_por_pulso=None) ou em mm."""
        o = odo[:, list(idx)].astype(float)
        o = o - o[0]
        inc = np.diff(o, axis=0, prepend=o[:1])
        dt = np.diff(tempo_s, prepend=tempo_s[0])

        def soma_movel(x):
            return pd.Series(x).rolling(janela, center=True, min_periods=10).sum().to_numpy()

        soma_dt = np.maximum(soma_movel(dt), 1e-6)
        r0 = np.abs(np.nan_to_num(soma_movel(inc[:, 0]) / soma_dt))
        r1 = np.abs(np.nan_to_num(soma_movel(inc[:, 1]) / soma_dt))

        movendo = np.maximum(r0, r1) > v_min_pulsos_s
        esc0 = movendo & (r0 < lim_escorrega * r1)   # odômetro 0 escorregando
        esc1 = movendo & (r1 < lim_escorrega * r0)   # odômetro 1 escorregando

        inc_f = np.where(esc0, inc[:, 1], np.where(esc1, inc[:, 0], 0.5 * (inc[:, 0] + inc[:, 1])))
        fundido = np.cumsum(inc_f)
        return fundido if mm_por_pulso is None else fundido * mm_por_pulso


    @classmethod
    def create(
            cls,
            caminho_arquivo_blk: str | Path,
            caminho_arquivo_ck: str | Path
            ) -> list[UsData]:
        """
        Cria um objeto UsData com base em um arquivo de inspecao emitido pelas
        ferramentas da IntegralIMI.

        Parameters
        ----------
        - caminho_arquivo : str | Path
            - Caminho do arquivo nde que contém a inspeção.

        Returns
        -------
        - list[UsData]
            - lista contendo um objeto UsData para cada canal de inspeção
              contido no arquivo nde.

        Examples
        --------
        >>> UsDataFromBlkOdo.create("caminho/arquivo/blk/exemplo.blk")
        list[UsData]
        """

        DISTANCIA_SENSORES_MM = 7

        lista_usdata = []

        if isinstance(caminho_arquivo_blk, str):
            caminho_arquivo_blk = Path(caminho_arquivo_blk)

        array_data, array_odometro_bruto, array_ts = cls._get_blk_data(caminho_arquivo_blk)
        array_odometro = cls._ajustar_array_odometro(
                array_odometro_bruto,
                array_ts,
                mm_por_pulso= np.pi * 50 / 400
                )
        ck_data = cls._get_ck_data(caminho_arquivo_ck)

        diametro_odometro_mm = ck_data["odometerDiameter"]
        distancia_entre_sensores_mm = DISTANCIA_SENSORES_MM
        distancia_odometros_mm = ck_data["toolDiameterValueMM"]
        pontos_por_revolucao = ck_data["odometerPulses"]

        lista_usdata.append(array_odometro)

        plt.plot(array_odometro_bruto[:, 0])
        plt.plot(array_odometro_bruto[:, 1])
        plt.plot(array_odometro)
        plt.show()


        return lista_usdata


if __name__ == "__main__":
    import sys
    import matplotlib.pyplot as plt

    arquivo = Path("/home/dbclima/Downloads/Tetus/Teste Chapa LNDC/Teste velocidade/V60_volta.blk")
    arquivo_config = Path("/home/dbclima/Repositories/IntegralIMI/simul_robot_us/sample_data/thicc_16ch_10-25.4mm.ck")

    assert arquivo.exists()
    assert arquivo_config.exists()

    data = UsDataFromBlkOdo.create(arquivo, arquivo_config)

