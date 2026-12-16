"""
Módulo `Shared` que configura informações importantes para mais de um elemento do modelo MVC.
Segue o princípio de `Single Source of Truth` para que a mesma coisa não seja definida em
diversos arquivos, podendo assim gerar conflitos ou dificuldade de manutenção.

Arquivos
---------
- `constantes.py`
    - Inicializa algumas constantes usadas no software
- `enums.py`
    - Cria tipos enumerados que facilitam a interpretação semântica do código.
"""

from .enums import *

from .constants import *

from .file_types import FACTORY_DICT