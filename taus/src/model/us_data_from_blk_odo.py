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

@dataclass
class NuvemPontos:
    x: NDArray[np.float32]
    y: NDArray[np.float32]
    ascans: NDArray[np.int32]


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
            param: tuple[list[NDArray[np.int64]], list[NDArray[np.int64]]],
            amostra: PigData.Sample
            ) -> None:

        lista_data, lista_odo = param
        lista_data.append(amostra.data[0][0].copy())

        lista_odo.append(amostra.odometer.copy())

    @classmethod
    def _get_blk_data(
            cls,
            caminho_arquivo: Path,
            ) -> tuple[NDArray[np.int64], NDArray[np.int64]]:

        lista_data = []
        lista_odo = []
        parametros = [lista_data, lista_odo]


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

        return np.array(lista_data), np.array(lista_odo)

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
    def _calcular_nova_orientacao(
            cls,
            delta_odometro: NDArray[int, int],
            vetor_direcao: NDArray[int]

    @classmethod
    def _is_rotacao(
            cls,
            delta_odo: NDArray[np.int32]
            ) -> bool:

        return ((delta_odo[0] * delta_odo[1]) < 0)

    @classmethod
    def _calcular_posicao_movimento_retilineo(
            cls,
            centro: NDArray[np.float32],
            vetor_direcao_unitario: NDArray[np.float32],
            norma: float
            ) -> NDArray[np.float32]:

        return centro + vetor_direcao_unitario * norma


    @classmethod
    def _salvar_sensores(
            cls,
            nv: NuvemPontos,
            indice_leitura: int,
            vetor_direcao_unitario: NDArray[np.float32],
            posicao: NDArray[np.float32],
            array_sensores: NDArray[np.int32]
        ) -> None:
        # Continuar daqui

        pass

    @classmethod
    def _salvar_translacao(
            cls,
            nv: NuvemPontos,
            indice_leitura: int,
            posicao: NDArray[np.float32],
            delta_odometro: NDArray[np.int32],
            vetor_direcao_unitario: NDArray[np.float32],
            pts_to_mm: float,
            array_sensores: NDArray[np.float32]
            ) -> None:

        if (delta_odometro[0] == delta_odometro[1]):
            distancia_percorrida = delta_odometro * pts_to_mm
            posicao_resultante = cls._calcular_posicao_movimento_retilineo(
                    posicao,
                    vetor_direcao_unitario,
                    distancia_percorrida
                )

            cls._salvar_sesores(
                    nv,
                    indice_leitura,
                    posicao,
                    vetor_direcao_unitario,
                    array_sensores
                )

        pass


    @classmethod
    def _get_nuvem_pontos(
            cls,
            array_data: NDArray[np.int64],
            array_odometro: NDArray[np.int64],
            diametro_odometro_mm: float,
            distancia_entre_sensores_mm: float,
            distancia_odometros_mm: float,
            pontos_por_revolucao: float
        ) -> NuvemPontos:

        # Configuracao inicial
        centro = DEFAULT_CENTRO_VEICULO
        vetor_direcao_unitario = np.ndarray([1, 0])

        qtd_sensores = array_data.shape[1]
        qtd_leituras = array_data.shape[0]
        qtd_amostras = qtd_leituras * qtd_sensores
        qtd_pontos_por_ascan = array_data.shape[2]


        # Inicializacao
        nv = NuvemPontos(
                np.zeros([qtd_amostras], dtype=np.float32),
                np.zeros([qtd_amostras], dtype=np.float32),
                np.zeros([qtd_amostras, qtd_pontos_por_ascan], dtype=np.int32)
            ) 

        leitura_zero = array_data[0,:,:]
        for idx_sensor in range(qtd_sensores):
            x_0, y_0 = centro
            # Verificar se existe offset em x na leitura dos BLKS (duas coroas)
            nv.x[idx_sensor] = x_0
            nv.y[idx_sensor] = y_0 + (idx_sensor - (qtd_sensores - 1) / 2) * distancia_entre_sensores_mm

            nv.ascans[idx_sensor, :] = leitura_zero[idx_sensor, :]

        # Prenchendo Nuvem de Pontos
        for idx_leitura in range(1, qtd_leituras):
            delta_odometro = array_odometro[idx_leitura] - array_odometro[idx_leitura - 1]
            for idx_sensor in range(qtd_sensores):
                if cls._is_rotacao(delta_odometro):
                    
                    # print("Movimento de rotacao")
                    pass

                else:
                    # print("Movimento de translação")
                    print("delta odometro translação = ", delta_odometro)

                    # assert delta_odometro[0] == delta_odometro[1]
                    circunferencia = np.pi * diametro_odometro_mm
                    odo_pts_to_cm = circunferencia / pontos_por_revolucao
                    distancia_percorrida_mm = delta_odometro[0] * odo_pts_to_cm
                    print(distancia_percorrida_mm)
                    pass
                
                break


        return nv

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

        array_data, array_odometro = cls._get_blk_data(caminho_arquivo_blk)
        ck_data = cls._get_ck_data(caminho_arquivo_ck)

        diametro_odometro_mm = ck_data["odometerDiameter"]
        distancia_entre_sensores_mm = DISTANCIA_SENSORES_MM
        distancia_odometros_mm = ck_data["toolDiameterValueMM"]
        pontos_por_revolucao = ck_data["odometerPulses"]

        nv = cls._get_nuvem_pontos(
                array_data,
                array_odometro,
                diametro_odometro_mm,
                distancia_entre_sensores_mm,
                distancia_odometros_mm,
                pontos_por_revolucao
            )

        return lista_usdata


if __name__ == "__main__":
    import sys

    arquivo = Path("/home/dbclima/Repositories/simul_robot_us/blks/Front/2026_08_27/20260827_094841.blk")
    arquivo_config = Path("/home/dbclima/Repositories/simul_robot_us/blks/Front/2026_08_27/20260827_094841.blk.ck")

    assert arquivo.exists()
    assert arquivo_config.exists()

    data = UsDataFromBlkOdo.create(arquivo, arquivo_config)
    print(data)

