"""
Módulo `Controller` que descreve como a view deve interagir com o modelo de dados
seguindo os moldes do padrão de projeto MVC.

Arquivos
---------
- `main_controller.py`
    - Descreve o comportamento de ações gerais da interface.
- `context_manager.py`
    - Descreve o administrador de contextos geral e específico de cada arquivo aberto na interface.
- `file_tree_controller.py`
    - Descreve o comportamento da árvore de arquivos presente na interface.
- `path_manager.py`
    - Abstrai os caminhos importantes para pastas de persistência de dados na interface.
- `graph_controller.py`
    - Descreve o comportamento de ações da interface relacionadas ao display comum entre todos os gráficos.
- `ascan_controller.py`
    - Descreve o comportamento do display do A-Scan e suas funcionalidades interativas.
- `bscan_controller.py`
    - Descreve o comportamento do display do B-Scan e suas funcionalidades interativas.
- `cscan_controller.py`
    - Descreve o comportamento do display do C-Scan e suas funcionalidades interativas.
- `sscan_controller.py`
    - Descreve o comportamento do display do D-Scan e suas funcionalidades interativas.
- `plot_3d_controller.py`
    - Descreve o comportamento do display em 3d dos dados da interface.

Notes
-----
Originalmente, no modelo MVC, existe um controller para cada "tela" da interface. Porém, como a interface gira em torno
de uma única tela complexa (carregada de elementos e funcionalidades), foi dividido o papel do controller principal em
diferentes controllers (como o controller gráfico, etc...).
"""

from .main_presenter import MainController
from .graph_controller import GraphController
from .file_tree_controller import FileTreeController
from .plot_3d_controller import Plot3dController

from .context_manager import ContextManager, FileContext
from .path_manager import PathManager

from .ascan_controller import AscanController
from .bscan_controller import BscanController
from .sscan_controller import SscanController
from .cscan_controller import CscanController
