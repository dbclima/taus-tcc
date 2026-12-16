"""
Módulo `Model` que descreve o modelo de dados do software seguindo os moldes do
padrão de projeto MVC.

Arquivos
---------
- `us_data.py`
    - Cria o tipo de dados manipulado pela interface
- `us_data_from_x3.py`
    - Cria factorie para a instanciação de objetos `UsData` a partir de `.nde`
- `us_data_from_us_data.py`
    - Cria factory para a instanciação de objetos `UsData` outros `UsData`
- `us_data_from_blk.py`
    - Cria factory para a instanciação de objetos `UsData` a partir de `.blk`

Arquivos Auxiliares
---------
- `utils_dict.py`
    - Cria funções auxiliares para manipular e navegar dicionários python
      advindos de arquivos `JSON`
- `utils_h5py.py`
    - Cria funções auxiliares para manipular arquivos que seguem o formato
      `HD5F`

Notes
-----
O modelo descreve detalhadamente o tipo de dado `UsData` e cria métodos
convenientes para a extração de informações do mesmo. Este modelo dialoga com
o controller que por sua vez modifica a interface (view).
"""

from .us_data import UsData, GateType, Gate, Eixo
from .us_data_from_us_data import UsDataFromUsData
# from .factories.us_data_from_x3 import UsDataFromX3
# from .factories.us_data_from_blk import UsDataFromBlk
from .factories.us_data_from_usd import UsDataFromUsd
