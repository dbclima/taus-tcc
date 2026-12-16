"""
Módulo `us_data.py` que descreve os arquivos de dados de inspeções de
ultrassom.

Classes
---------
- Gate
    - Classe de Dados que armazena informações sobre os gates de inspeção.
- Eixo
    - Classe de Dados que armazena informações sobre os eixos de inspeção.
- UsData
    - Classe que agrega todas as classes anteriores, remontando todas as
      informações da inspeção de ultrassom.

Notes
-----
Este módulo implementa as classes de dados utilizadas pelo software, mas a
instanciação desses objetos é bastante complexa. Evite criá-los do zero.
Utilize as factories definidas neste módulo.
"""

# Bibliotecas Padrão
from dataclasses import dataclass
from pathlib import Path
import pickle as pkl

# Bibliotecas Instaladas
import numpy as np

# Bibliotecas Locais
from ..shared import (
    CscanRule,
    GateType,
    AxisType,
    GraphState,
    ZAxisUnit,
    AscanAmplitude
)


@dataclass
class Gate:
    """
    Classe que descreve os gates utilizados na inspeção de ultrassom.

    Parameters & Attributes
    ----------
    - x_i : float
        - Limite esquerdo (inicio) do gate no eixo x
    - x_f : float
        - Limite direito (final) do gate no eixo x
    - y_i : float
        - Limite esquerdo (inicio) do gate no eixo y
    - y_f : float
        - Limite direito (final) do gate no eixo y
    - tipo: GateType
        - Tipo de gate descrito
    """
    x_i: float
    x_f: float
    y_i: float
    y_f: float


@dataclass
class Eixo:
    """
    Classe que armazena informações de reconstrução de eixos.

    Parameters & Attributes
    ----------
    - offset: float
        - Valor da posicao inicial do eixo
    - qtd_pontos: int
        - Quantidade de pontos no eixo
    - step_size: float
        - Valor do passo / Distância entre pontos
    """
    offset: float
    qtd_pontos: int
    step_size: float


@dataclass
class UsData:
    ALTURA_GATE_I = 20
    ALTURA_GATE_A = 40
    ALTURA_GATE_B = 60

    """Classe que descreve as inspeções de Ultrassom"""
    amplitude: np.ndarray
    axis: dict[AxisType, Eixo]
    gates: dict[GateType, Gate]
    velocidade_mps: float
    unidade_eixo_z: ZAxisUnit
    unidade_amplitude_ascan: AscanAmplitude

    def get_x_axis(self) -> np.ndarray:
        """
        Array referente ao eixo X da inspeção de ultrassom.

        O eixo X é o horizontal no plot de C-Scan.

        Returns
        -------
        - np.ndarray
            - Array numpy contendo os valores de cada amostra no eixo Y.

        Examples
        --------
        >>> us_data.get_x_axis()
        [0, 0.001, 0.002, ... , 1.000]
        """
        eixo_x = self.axis[AxisType.X]

        eixo_espaco = np.linspace(
            eixo_x.offset,
            eixo_x.offset + (eixo_x.qtd_pontos * eixo_x.step_size),
            eixo_x.qtd_pontos
        )

        return eixo_espaco

    def get_y_axis(self) -> np.ndarray:
        """
        Array referente ao eixo Y da inspeção de ultrassom.

        O eixo Y é o vertical no plot de C-Scan.

        Returns
        -------
        - np.ndarray
            - Array numpy contendo os valores de cada amostra no eixo Y.

        Examples
        --------
        >>> us_data.get_y_axis()
        [0, 0.001, 0.002, ... , 1.000]
        """
        eixo_y = self.axis[AxisType.Y]

        eixo_espaco = np.linspace(
            eixo_y.offset,
            eixo_y.offset + (eixo_y.qtd_pontos * eixo_y.step_size),
            eixo_y.qtd_pontos
        )

        return eixo_espaco

    def get_z_axis(self) -> np.ndarray:
        """
        Array referente ao eixo Z da inspeção de ultrassom.

        O eixo Z é o horizontal no plot de A-Scan.

        Returns
        -------
        - np.ndarray
            - Array numpy contendo os valores de cada amostra no eixo Z.

        Examples
        --------
        >>> us_data.get_z_axis()
        [0, 0.001, 0.002, ... , 1.000]
        """
        eixo_z = self.axis[AxisType.Z]

        eixo_espaco = np.linspace(
            eixo_z.offset,
            eixo_z.offset + (eixo_z.qtd_pontos * eixo_z.step_size),
            eixo_z.qtd_pontos
        )

        match(self.get_unidade_eixo_z()):
            case ZAxisUnit.SPACE:
                return eixo_espaco

            case ZAxisUnit.TIME:
                velocidade_mmps = self.velocidade_mps * 1000
                return eixo_espaco / velocidade_mmps

            case _:
                raise ValueError("Unidade de eixo Z inválida")

    def get_unidade_amplitude_ascan(self) -> AscanAmplitude:
        """
        Informação da Unidade de amplitude do Ascan.

        Returns
        -------
        - AmplitudeAscan
            - Unidade de amplitude do Ascan.

        Examples
        --------
        >>> us_data.get_unidade_amplitude_ascan()
        AmplitudeAscan.PERCENT
        """
        return self.unidade_amplitude_ascan

    def set_unidade_amplitude_ascan(self, unidade: AscanAmplitude) -> None:
        """
        Define a unidade de medida da amplitude do Ascan.

        As unidades possíveis são Percent e Decibel.

        Parameters
        ----------
        - unidade : AmplitudeAscan
            - unidade de medida da amplitude do Ascan.

        Examples
        --------
        >>> us_data.set_gate(UnidadeEixoZ.TEMPO)
        None
        """
        if (unidade not in AscanAmplitude):
            raise ValueError("Unidade de Amplitude Inválida")

        self.unidade_amplitude_ascan = unidade

    def get_unidade_eixo_z(self) -> ZAxisUnit:
        """
        Informação da Unidade de medida do eixo Z.

        Returns
        -------
        - UnidadeEixoZ
            - Unidade do eixo Z.

        Examples
        --------
        >>> us_data.get_unidade_eixo_z()
        UnidadeEixoZ.TEMPO
        """
        return self.unidade_eixo_z

    def set_unidade_eixo_z(self, unidade: ZAxisUnit) -> None:
        """
        Define a unidade de medida do eixo Z.

        As unidades possíveis são Tempo e Distância.

        Parameters
        ----------
        - unidade : UnidadeEixoZ
            - unidade de medida do eixo z.

        Examples
        --------
        >>> us_data.set_gate(UnidadeEixoZ.TEMPO)
        None
        """

        print("unidade_eixo_z setada como", unidade)
        if (unidade not in ZAxisUnit):
            raise ValueError("Unidade de eixo Z inválida")

        self.unidade_eixo_z = unidade
        return None

    def _get_amplitude_maxima_gate(
            self,
            ascan: np.ndarray,
            eixo: np.ndarray,
            gate_tipo: GateType
    ) -> tuple[float, int]:
        """
        Extrai informação de amplitude de um A-scan com base em um gate.

        Considera o valor de amplitude máxima que passa pelos limites em X do
        gate selecionado.

        Parameters
        ----------
        - ascan : np.ndarray
            - Array de amplitudes A-scan
        - eixo: np.ndarray
            - Array do eixo do ascan (comumente eixo z)
        - gate_tipo: GateType
            - Gate selecionado para definir os limites da extração em X

        Returns
        -------
        - float
            - Valor máximo da amplitude do A-Scan nos limites do gate
              selecionado.
        - int
            - Índice do valor máximo da amplitude do A-Scan nos limites do gate
              selecionado.

        Examples
        --------
        >>> us_data._get_amplitude_maxima_gate(
        >>>     np.array([1, 2, 3, 4, 5, 4, 3, 2, 1]),
        >>>     np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]),
        >>>     GateType.GATE_A
        >>> )
        5.0, 4
        """

        x, _ = self.get_gate_plot(gate_tipo)
        x_i, x_f = x
        mascara = (eixo > x_i) & (eixo < x_f)

        # Verificar o que há de errado aqui
        # print(eixo[0], eixo[-1])

        regiao_gate = ascan[mascara]
        amplitude_maxima_regiao = np.amax(regiao_gate)
        idx_amplitude_maxima_regiao = np.argmax(regiao_gate)

        return (
            amplitude_maxima_regiao,
            np.argmax(mascara) + idx_amplitude_maxima_regiao
        )

    def _calcular_amplitude_cscan(
            self,
            linha: int,
            coluna: int,
            regra_cscan: CscanRule
    ) -> float:
        """
        Extrai informação de amplitude de um A-scan, considerando a regra de
        criação do C-Scan.

        Parameters
        ----------
        - linha : int
            - Índice da linha do A-Scan
        - coluna: int
            - Índice da coluna do A-Scan
        - regra_cscan: RegraCscan
            - Índice do gate (para o caso da inspeção ter múltiplos gates)

        Returns
        -------
        - float
            - Valor máximo da amplitude do A-Scan nos limites do gate.

        Examples
        --------
        >>> us_data._calcular_amplitude_cscan(0, 0, RegraCscan.A)
        42.0
        """

        ascan, eixo = self.get_ascan(linha, coluna)

        match(regra_cscan):
            case CscanRule.A:
                valor_cscan_pontual, _ = self._get_amplitude_maxima_gate(
                    ascan, eixo, GateType.GATE_A)
                return valor_cscan_pontual

            case CscanRule.B:
                valor_cscan_pontual, _ = self._get_amplitude_maxima_gate(
                    ascan, eixo, GateType.GATE_B)
                return valor_cscan_pontual

            case CscanRule.I:
                valor_cscan_pontual, _ = self._get_amplitude_maxima_gate(
                    ascan, eixo, GateType.GATE_I)
                return valor_cscan_pontual

            case CscanRule.A_MINUS_B:
                amplitude_gate_a, _ = self._get_amplitude_maxima_gate(
                    ascan, eixo, GateType.GATE_A)
                amplitude_gate_b, _ = self._get_amplitude_maxima_gate(
                    ascan, eixo, GateType.GATE_B)
                valor_cscan_pontual = amplitude_gate_a - amplitude_gate_b

                return valor_cscan_pontual

            case CscanRule.WIDTH_A_MENOS_B:
                _, idx_amplitude_gate_a = self._get_amplitude_maxima_gate(
                    ascan, eixo, GateType.GATE_A
                )
                _, idx_amplitude_gate_b = self._get_amplitude_maxima_gate(
                    ascan, eixo, GateType.GATE_B
                )
                valor_cscan_pontual = idx_amplitude_gate_b - idx_amplitude_gate_a
                valor_cscan_pontual *= (eixo[1] - eixo[0])

                return valor_cscan_pontual

            case CscanRule.WIDTH_A:
                _, idx_amplitude_gate_a = self._get_amplitude_maxima_gate(
                    ascan, eixo, GateType.GATE_A
                )
                valor_cscan_pontual = idx_amplitude_gate_a
                valor_cscan_pontual *= (eixo[1] - eixo[0])

                return valor_cscan_pontual

            case _:
                raise NotImplementedError("Regra C-Scan não implementada")

    def set_posicao_gate(
        self,
        ponto_1: tuple[int],
        ponto_2: tuple[int],
        tipo_gate: GateType
    ) -> None:
        """
        Define os limites no eixo Z onde se encontra o gate para o gate de índice `gate_idx`.

        Parameters
        ----------
        - ponto_1 : tuple[int]
            - Ponto 1 do segmento de reta que forma o gate
        - ponto_2: tuple[int]
            - Ponto 2 do segmento de reta que forma o gate
        - gate_type: GateType
            - Tipo do gate que foi modificado.

        Examples
        --------
        >>> us_data.set_gate((0.42, 40), (0.80, 40), GateType.GATE_A)
        None
        """

        assert (tipo_gate in GateType), "Indice de gate invalido"

        gate_anterior = self.gates[tipo_gate]

        self.gates[tipo_gate] = Gate(
            ponto_1[0], ponto_2[0], ponto_1[1], gate_anterior.x_f)

    def get_shape(self) -> tuple[int]:
        """
        Informação de dimensão da inspeção.

        Returns
        -------
        - tuple[int]
            - Dimensões da matriz de amplitudes [x, y, z]
                - x: linhas
                - y: colunas
                - z: profundidade

        Examples
        --------
        >>> us_data.get_shape()
        (500, 300, 510)
        """

        colunas, linhas, profundidade = self.amplitude.shape
        return linhas, colunas, profundidade

    def get_ascan(
        self,
        linha: int,
        coluna: int
    ) -> tuple[np.ndarray, np.ndarray]:
        """
        Informações para plot do A-Scan de índice [linha, coluna].

        Para reconstruir o plot do A-Scan basta as informações da amplitude de
        cada amostra e sua posição no eixo z.

        Parameters
        ----------
        - linha : int
            - Índice da linha do A-Scan
        - coluna: int
            - Índice da coluna do A-Scan

        Returns
        -------
        - tuple[np.ndarray, np.ndarray]
            - Numpy array de amplitudes do A-Scan
            - Numpy array de eixo Z

        Examples
        --------
        >>> us_data.get_ascan(0, 0)
        ([100.0, 200.0, -50.0, ..., 5.0], [0, 0.001, 0.002, ... , 1.000])
        """

        amplitude = self.amplitude[coluna, linha, :]

        match(self.unidade_amplitude_ascan):
            case AscanAmplitude.DECIBEL:
                amplitude = 20 * np.log10(amplitude)
            case AscanAmplitude.PERCENT:
                amplitude = amplitude

        return amplitude, self.get_z_axis()

    def get_cscan(
        self,
        regra_cscan: CscanRule
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Informações para plot do C-Scan com base no gate selecionado.

        Para reconstruir o plot do C-Scan basta informação do mapa de
        amplitudes com base em um gate e os eixos X e Y (Horizontal
        e Vertical).

        Parameters
        ----------
        - regra_cscan : RegraCscan
            - Regra utilizada para extrair o valor do C-Scan relativo a cada
              A-Scan

        Returns
        -------
        - tuple[np.ndarray, np.ndarray, np.ndarray]
            - Numpy array de amplitudes
            - Numpy array de eixo X
            - Numpy array de eixo Y

        Examples
        --------
        >>> us_data.get_cscan(0, 0)
        ([[100.0, 200.0, -50.0, ...,  5.0],
         [100.0, 198.0, -70.0, ..., -1.0],
         ...
         [90.0,  190.0, -70.0, ...,  0.0]],
         [0, 0.001, 0.002, ... , 1.000],
         [0, 0.002, 0.004, ... , 0.500])
        """

        assert regra_cscan in CscanRule

        n_colunas, n_linhas, _ = self.amplitude.shape
        cscan = np.zeros((n_linhas, n_colunas))

        for i in range(n_linhas):
            for j in range(n_colunas):
                cscan[i, j] = self._calcular_amplitude_cscan(i, j, regra_cscan)

        return cscan, self.get_x_axis(), self.get_y_axis()

    def get_sscan(self, coluna: int) -> tuple[np.ndarray]:
        """
        Informações para plot do S-Scan com base na coluna selecionada.

        Para reconstruir o plot do S-Scan basta extrair as informações de
        amplitude de todos os A-Scans ao longo de toda uma coluna. Além disso,
        retorna os eixos os eixos Y e Z para dimensionar o plot.

        Parameters
        ----------
        - coluna : int
            - Índice da coluna selecionada para selecionar o S-scan

        Returns
        -------
        - tuple[np.ndarray, np.ndarray, np.ndarray]
            - Numpy array de amplitudes
            - Numpy array de eixo Y
            - Numpy array de eixo Z

        Examples
        --------
        >>> us_data.get_sscan(0, 0)
        ([[100.0, 200.0, -50.0, ...,  5.0],
         [100.0, 198.0, -70.0, ..., -1.0],
         ...
         [90.0,  190.0, -70.0, ...,  0.0]],
         [0, 0.001, 0.002, ... , 1.000],
         [0, 0.002, 0.004, ... , 0.500])
        """

        amplitude = self.amplitude[coluna, :, :]

        return (
            amplitude,
            self.get_y_axis(),
            self.get_z_axis()
        )

    def get_bscan(self, linha: int) -> tuple[np.ndarray]:
        """
        Informações para plot do B-Scan com base na linha selecionada.

        Para reconstruir o plot do B-Scan basta extrair as informações de
        amplitude de todos os A-Scans ao longo de toda uma linha. Além disso,
        retorna os eixos os eixos X e Z para dimensionar o plot.

        Parameters
        ----------
        - linha : int
            - Índice da linha selecionada para selecionar o B-scan

        Returns
        -------
        - tuple[np.ndarray, np.ndarray, np.ndarray]
            - Numpy array de amplitudes
            - Numpy array de eixo X
            - Numpy array de eixo Z

        Examples
        --------
        >>> us_data.get_bscan(0, 0)
        ([[100.0, 200.0, -50.0, ...,  5.0],
         [100.0, 198.0, -70.0, ..., -1.0],
         ...
         [90.0,  190.0, -70.0, ...,  0.0]],
         [0, 0.001, 0.002, ... , 1.000],
         [0, 0.002, 0.004, ... , 0.500])
        """

        amplitude = self.amplitude[:, linha, :]

        return (
            amplitude,
            self.get_x_axis(),
            self.get_z_axis()
        )

    def _get_fator_unidade_eixo_z(
        self,
        unidade: ZAxisUnit
    ) -> float:

        velocidade_mmps = self.velocidade_mps * 1000

        match(unidade):
            case ZAxisUnit.TIME:
                fator = 1 / velocidade_mmps

            case ZAxisUnit.SPACE:
                fator = 1

        return fator

    def get_gate_plot(
        self,
        gate_tipo: GateType
    ) -> tuple[list[int], list[int]]:
        """
        Informações para plot do Gate.

        Retorna informações para plot do gate com base em seu índice, através
        de seus limites em Z e de amplitude.

        Parameters
        ----------
        - gate_tipo : GateType
            - Tipo do gate que deve retornar

        Returns
        -------
        - tuple[list]
            lista abscissas
                - Limite esquerdo do eixo das abscissas
                - Limite direito do eixo das abscissas
            - lista ordenadas
                - Limite esquerdo do eixo das ordenadas
                - Limite direito do eixo das ordenadas

        Examples
        --------
        >>> us_data.get_gate_plot(0)
        ([0.1, 0.6], [50, 50])
        """

        assert gate_tipo in GateType

        fator = self._get_fator_unidade_eixo_z(self.unidade_eixo_z)

        gate = self.gates[gate_tipo]

        return (
            [gate.x_i * fator, gate.x_f * fator],
            [gate.y_i, gate.y_i]
        )

    def get_regras_cscan_validas(self) -> list[CscanRule]:
        """
        Retorna as regras suportadas para plot do C-Scan

        Verifica quais gates estão presentes na inspeção atual e determina
        quais tipos de regra são aplicáveis.

        Returns
        -------
        - list[RegraCscan]
            - lista contendo as regras aplicáveis ao `UsData` atual com base
              nos gates presentes

        Examples
        --------
        >>> us_data.get_regras_cscan_validas()
        [RegraCscan.B]
        """

        gates_presentes = list(self.gates.keys())
        regras_validas = []

        if GateType.GATE_A in gates_presentes:
            regras_validas.append(CscanRule.A)
            regras_validas.append(CscanRule.WIDTH_A)

        if GateType.GATE_B in gates_presentes:
            regras_validas.append(CscanRule.B)

        if GateType.GATE_I in gates_presentes:
            regras_validas.append(CscanRule.I)

        if GateType.GATE_A in gates_presentes and GateType.GATE_B in gates_presentes:
            regras_validas.append(CscanRule.A_MINUS_B)
            regras_validas.append(CscanRule.WIDTH_A_MENOS_B)

        return regras_validas

    def get_graph_states_validos(self) -> list[GraphState]:
        gates_presentes = self.gates.keys()
        estados_validos = [GraphState.INSPECTION, GraphState.ROI]

        if GateType.GATE_A in gates_presentes and GateType.GATE_B in gates_presentes:
            estados_validos.append(GraphState.WIDTH_AMP)
            estados_validos.append(GraphState.WIDTH_MORPH)

        return estados_validos

    @classmethod
    def get_requisitos_regra_cscan(
        cls,
        regra_cscan: CscanRule
    ) -> list[GateType]:
        """
        Retorna os gates necessários para a aplicação de determinada regra passada por parâmetro.

        Parameters
        ----------
        - regra_cscan : RegraCscan
            - Tipo de regra de entrada

        Returns
        -------
        - list[GateType]
            - lista de Gates necessários para aplicação da regra

        Examples
        --------
        >>> us_data.get_requisitos_regra_cscan(RegraCscan.A)
        [Gatetype.GATE_A]
        """
        match (regra_cscan):
            case CscanRule.A:
                return [GateType.GATE_A]
            case CscanRule.B:
                return [GateType.GATE_B]
            case CscanRule.I:
                return [GateType.GATE_I]
            case CscanRule.A_MINUS_B:
                return [GateType.GATE_A, GateType.GATE_B]
            case CscanRule.WIDTH_A_MENOS_B:
                return [GateType.GATE_A, GateType.GATE_B]
            case CscanRule.WIDTH_A:
                return [GateType.GATE_A]

    @classmethod
    def get_requisitos_graph_state(
        self,
        estado: GraphState
    ) -> list[GraphState]:
        match (estado):
            case GraphState.INSPECTION | GraphState.ROI:
                return []

            case GraphState.WIDTH_AMP | GraphState.WIDTH_MORPH:
                return [GateType.GATE_A, GateType.GATE_B]

    def destroy_gate(self, tipo_gate: GateType) -> None:
        """
        Retorna os gates necessários para a aplicação de determinada regra
        passada por parâmetro.

        Parameters
        ----------
        - regra_cscan : RegraCscan
            - Tipo de regra de entrada

        Returns
        -------
        - list[GateType]
            - Lista de Gates necessários para aplicação da regra

        Examples
        --------
        >>> us_data.get_requisitos_regra_cscan(RegraCscan.A)
        [Gatetype.GATE_A]
        """
        del self.gates[tipo_gate]

        return None

    def create_gate(self, tipo_gate: GateType) -> None:
        """
        Cria e adiciona um gate novo no dado.

        O tipo de gate deve ser informado por parâmetro. Sobrescreverá o gate
        caso já exista.

        Parameters
        ----------
        - tipo_gate : GateType
            - Tipo de gate que será criado

        Examples
        --------
        >>> us_data.create_gate(GateType.GATE_I)
        None
        """
        if tipo_gate not in GateType:
            raise ValueError("Tipo de Gate não reconhecido")

        eixo_z = self.get_z_axis()
        amplitude_eixo_z = (eixo_z[-1] - eixo_z[0])

        x_i = (amplitude_eixo_z / 3) + eixo_z[0]
        x_f = (amplitude_eixo_z * 2 / 3) + eixo_z[0]

        match(tipo_gate):
            case GateType.GATE_I:
                altura = self.ALTURA_GATE_I

            case GateType.GATE_A:
                altura = self.ALTURA_GATE_A

            case GateType.GATE_B:
                altura = self.ALTURA_GATE_B

        self.gates[tipo_gate] = Gate(x_i, x_f, altura, altura)

        return None

    def _get_espessura(
        self,
        linha: int,
        coluna: int
    ) -> tuple[float, float, float]:
        ascan, eixo = self.get_ascan(linha, coluna)

        if GraphState.WIDTH_AMP not in self.get_graph_states_validos():
            raise SystemError(
                "São necessários os gates A e B para o cálculo da espessura.")

        amplitude_maxima_a, idx_amplitude_maxima_a = self._get_amplitude_maxima_gate(
            ascan, eixo, GateType.GATE_A
        )
        amplitude_maxima_b, idx_amplitude_maxima_b = self._get_amplitude_maxima_gate(
            ascan, eixo, GateType.GATE_B
        )

        menor_idx = min(idx_amplitude_maxima_a, idx_amplitude_maxima_b)
        maior_idx = max(idx_amplitude_maxima_a, idx_amplitude_maxima_b)

        parede_inferior = eixo[menor_idx]
        parede_superior = eixo[maior_idx]
        espessura = np.abs(parede_superior - parede_inferior)

        if parede_inferior == parede_superior:
            raise IndexError(
                "A amplitude máxima dos gates é a mesma. Gates devem ser reposicionados."
            )

        return parede_inferior, parede_superior, espessura

    def get_grafico_espessura_vertical(
        self,
        coluna: int
    ) -> tuple[np.ndarray, np.ndarray]:
        n_linhas, _, _ = self.get_shape()

        contorno_esquerdo = np.empty(n_linhas)
        contorno_direito = np.empty(n_linhas)
        espessura = np.empty(n_linhas)

        for linha in range(n_linhas):
            espessura_info = self._get_espessura(
                linha, coluna
            )
            posicao_primeiro_eco, posicao_segundo_eco, espessura_entre_ecos = espessura_info
            contorno_esquerdo[linha] = posicao_primeiro_eco
            contorno_direito[linha] = posicao_segundo_eco
            espessura[linha] = espessura_entre_ecos

        return contorno_esquerdo, contorno_direito, espessura

    def get_grafico_espessura_horizontal(
        self,
        linha: int
    ) -> tuple[np.ndarray, np.ndarray]:
        _, n_colunas, _ = self.get_shape()

        contorno_inferior = np.empty(n_colunas)
        contorno_superior = np.empty(n_colunas)
        espessura = np.empty(n_colunas)

        for coluna in range(n_colunas):
            espessura_info = self._get_espessura(
                linha, coluna
            )
            posicao_primeiro_eco, posicao_segundo_eco, espessura_entre_ecos = espessura_info
            contorno_inferior[coluna] = posicao_primeiro_eco
            contorno_superior[coluna] = posicao_segundo_eco
            espessura[coluna] = espessura_entre_ecos

        return contorno_inferior, contorno_superior, espessura

    def to_npz(self, caminho_arquivo: Path) -> None:
        """
        Converte os dados de ultrassom para um arquivo npz.

        Armazena no arquivo npz as informações de amplitude, os eixos x, y, z
        e os limites dos gates A, B e I. Caso o gate não conste, seus limites
        serão (-1, -1).

        Parameters
        ----------
        - caminho_arquivo : Path
            - Caminho do arquivo npz que será gerado.

        Examples
        --------
        >>> us_data.to_npz()
        None
        """
        gates = self.gates
        lista_gates = [GateType.GATE_A, GateType.GATE_B, GateType.GATE_I]

        limites_gates = []

        for gate in lista_gates:

            if gate in gates:
                limites_gates.append(
                    np.array([gates[gate].x_i, gates[gate].x_f]))
            else:
                limites_gates.append(np.array((-1, -1)))

        np.savez(
            caminho_arquivo,
            amplitudes=self.amplitude,
            x_axis=self.get_x_axis(),
            y_axis=self.get_y_axis(),
            z_axis=self.get_z_axis(),
            gate_a=limites_gates[0],
            gate_b=limites_gates[1],
            gate_i=limites_gates[2]
        )

        return None

    def to_pkl(self, caminho_arquivo: Path) -> None:
        """
        Converte os dados de ultrassom para um arquivo pkl.

        Serializa o UsData atual no formato pkl, permitindo sua abertura pela
        interface.

        Parameters
        ----------
        - caminho_arquivo : Path
            - Caminho do arquivo pkl que será gerado.

        Examples
        --------
        >>> us_data.to_pkl()
        None
        """

        with open(caminho_arquivo, "wb") as fp:
            pkl.dump(self, fp)

        return None

    def to_csv(self, caminho_arquivo: Path, sep=';') -> None:
        """
        Converte os dados de ultrassom para um arquivo csv.

        Armazena no csv as informações do eixo z (tempo e espaço) nas primeiras
        duas colunas. As demais representam uma coordenada no cscan (0,0) para
        a coluna contendo informações do ascan na primeira linha e primeira
        coluna no cscan.

        Parameters
        ----------
        - caminho_arquivo : Path
            - Caminho do arquivo csv que será gerado.

        Examples
        --------
        >>> us_data.to_csv()
        None
        """
        n_linhas, n_colunas, profundidade = self.get_shape()

        distancia = self.get_z_axis()

        velocidade_mmps = self.velocidade_mps * 1000
        tempo = distancia / velocidade_mmps

        with open(caminho_arquivo, "w") as csv:
            csv.write(f"lenght{sep}time{sep}")

            for i in range(n_linhas * n_colunas):
                csv.write(f"{i // n_colunas},{i % n_colunas}{sep}")

            csv.write("\n")

            for z in range(profundidade):
                csv.write(f"{distancia[z]}{sep}{tempo[z]}{sep}")
                for numero_elemento in range(n_linhas * n_colunas):
                    x = numero_elemento % n_colunas
                    y = numero_elemento // n_colunas
                    csv.write(
                        f"{self.amplitude[x, y, z]}{sep}")
                csv.write("\n")

        return None
