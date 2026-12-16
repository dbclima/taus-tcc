"""
Módulo `enums.py` que descreve os tipos enumerados que melhoram a semântica do código.

Classes
---------
- Tema
    - Tema da interface (Claro ou Escuro).
- DisplayState
    - Descreve a configuração dos gráficos na exibição dos dados.
- ScalePolicy
    - Define a escala utilizada nos gráficos (Preencher ou Escala Real).
- GraphState
    - Define os estados dos gráficos (Inspeção ou RoI).
- RegraCscan
    - Define as possíveis regras de plot do C-Scan com base nos gates.
- GateType
    - Define os tipos de gate possíveis.
- EixoType
    - Define os tipos de eixo possíveis.
- UnidadeEixoZ
    - Define os tipos de unidade do eixo Z
- AmplitudeAscan
    - Define os tipos de amplitude do A-Scan

Notes
-----
Este módulo implementa as classes de dados utilizadas pelo software, mas a instanciação desses objetos
É bastante complexa. Evite criá-los do zero utilizando as factories definidas neste módulo.
"""

# Bibliotecas Padrão
from enum import Enum, auto


class Theme(Enum):
    """Representa os tipos de tema possíveis."""
    LIGHT = auto()
    DARK = auto()


class DisplayState(Enum):
    """Representa as possíveis configurações de exibição dos gráficos na interface."""
    ALL = auto()
    ASCAN = auto()
    BSCAN = auto()
    CSCAN = auto()
    SSCAN = auto()


class ScalePolicy(Enum):
    """Representa as possíveis escalas utilizadas nos gráficos."""
    FILL = auto()
    REAL = auto()


class GraphState(Enum):
    """Representa os possíveis estados dos Gráficos."""
    INSPECTION = auto()
    WIDTH_AMP = auto()
    WIDTH_MORPH = auto()
    ROI = auto()


class CscanRule(Enum):
    """Representa as possíveis regras de plot do C-Scan com base nos gates."""
    A = auto()
    B = auto()
    I = auto()
    A_MINUS_B = auto()
    WIDTH_A_MENOS_B = auto()
    WIDTH_A = auto()
    # ESPESSURA_SEM_GATES = auto()

    @classmethod
    def get_regras_espessura(cls):
        return [
            cls.WIDTH_A,
            cls.WIDTH_A_MENOS_B
        ]


class GateType(Enum):
    """Representa os tipos de gate possíveis."""
    GATE_A = auto()
    GATE_B = auto()
    GATE_I = auto()


class AxisType(Enum):
    """Representa os tipos de eixo possíveis."""
    X = auto()
    Y = auto()
    Z = auto()


class ZAxisUnit(Enum):
    """Representa os tipos de unidade do eixo Z"""
    SPACE = auto()
    TIME = auto()


class AscanAmplitude(Enum):
    """Representa os tipos de amplitude do A-Scan"""
    PERCENT = auto()
    DECIBEL = auto()
