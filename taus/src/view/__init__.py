"""
Módulo `View` que descreve a aparência do software seguindo os moldes do padrão de projeto MVC.

Arquivos
---------
- `graph.py`
    - Cria uma classe base que padroniza o aspecto visual dos gráficos da interface
- `main_window.py`
    - Descreve a aparência e algumas configurações mínimas no aspecto visual da interface principal

Notes
-----
A `view` descreve detalhadamente o aspecto visual da interface e comportamento esperado.
Este módulo dialoga com o controller que por sua vez exibe os dados na `view`.
"""

from .main_window import JanelaAplicacao
from .graph import CustomGraph
from .color_bar_global import ColorBarGlobal
