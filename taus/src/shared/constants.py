"""
Módulo `constantes.py` que define algumas contantes utilizadas pelo software.

Constants
-----
- APP_NAME: `str`
    - Define o nome da janela principal.
- DFT_CONTEXT_NAME: `str`
    - Define o nome do arquivo de persistência do objeto de contexto da
      interface.
- DFT_GRAPH_STATE: `enums.GraphState`
    - Define o estado inicial dos gráficos da aplicação
- GATE_INDEX: `int`
    - Define o índice padrão do gate aberto (enquanto a interface não suporta
      múltiplos gates).
- LIMITES_NORMALIZACAO: `tuple[float, float]`
    - Tupla que define os limites de normalização na amplitude dos A-scans.
- DFT_UNIDADE_EIXO_Z: `UnidadeEixoZ`
    - Define a unidade padrão do eixo z.
- DFT_AMPLITUDE_ASCAN: `AmplitudeAscan`
    - Define a unidade de amplitude do ascan.

Notes
-----
Estão definidas nesse arquivo para facilitar a configuração de valores default e modificação de
decisões arbitrárias feitas ao longo do software
"""

# Bibliotecas Locais
from .enums import (
    GraphState,
    GateType,
    CscanRule,
    ZAxisUnit,
    AscanAmplitude
)

# Nome do app
APP_NAME = "Ust"

# Nome arquivo contexto
DFT_CONTEXT_NAME = "contexto.ust"

# Estado inicial do grafico
DFT_GRAPH_STATE = GraphState.INSPECTION

# Unidade eixo Z default
DFT_Z_AXIS_UNIT = ZAxisUnit.SPACE

# Amplitude A-Scan default
DFT_ASCAN_AMPLITUDE = AscanAmplitude.PERCENT

# Remover posteriormente, está aqui apenas para critério de teste
DFT_GATE = GateType.GATE_A

# Regra padrão de formação do C-Scan
DFT_CSCAN_RULE = CscanRule.A

# Limites da normalizacao das amplitudes dos A-Scans
NORMALIZATION_LIMITS = (0.0, 200.0)

# Separador de informações na statusbar
STATUS_BAR_MESSAGE_SEP = '|'

# Range de cor da colorbar global
DFT_CMAP_RANGE = (0, 100)

# Todos esses índices são referentes aos QStackWidget e QTabWidget presentes na view.
#
# DISCLAIMER:
#       De certa forma ferem o principio de "single source of truth". Poderia
#       ser feita uma verificação dinamica de qual tab possui o texto "width"
#       por exemplo, porem, qualquer eventual mudança quebraria o código de
#       forma que a solução seria complexa. Muda-los aqui não implicará na
#       mudança correta no código. Após qualquer mudança na GUI pelo QtDesigner
#       (ou outra ferramenta) verifique se esses índices ainda são válidos e
#       os modifique se necessário.

INDICE_STACK_BSCAN = 0
INDICE_STACK_H_WIDTH = 1
INDICE_TAB_H_WIDTH_AMP = 0
INDICE_TAB_H_WIDTH_MORPH = 1
INDICE_STACK_SSCAN = 0
INDICE_STACK_V_WIDTH = 1
INDICE_TAB_V_WIDTH_AMP = 0
INDICE_TAB_V_WIDTH_MORPH = 1
# Fim dos índices

# Posicao inicial de veiculo
DEFAULT_CENTRO_VEICULO = (0, 0)
