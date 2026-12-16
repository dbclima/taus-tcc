"""
Módulo `utils_dict.py` que descreve funções auxiliares para manipulação de dicionários
python convertidos de arquivos `JSON`.
    
Notes
-----
Este módulo foi criado para dar suporte à leitura de arquivos `.nde` que possuem como parte
da sua construção um arquivo `JSON` contendo informações de configuração e regras de leitura
e interpretação dos dados.
"""

# Bibliotecas Padrão
from typing import Union, Optional, Any

def dict_tree(elemento: Union[dict, list], prefix: str = '- ') -> None:
    """
    Printa a cadeia de `keys` dentro de um dicionário python.

    Função recursiva que itera e printa no `stdout` todas as chaves e valores do dicionário, procurando
    por sub-dicionários dentro dos values das `keys` anteriores e printa todos de forma hierárquica. Construída
    de forma 100% exploratória, pois não é utilizada de fato no modelo final, mas auxiliou a descoberta
    e compreensão da estrutura interna de arquivos `.nde`.

    Parameters
    ----------
    - elemento : Union[dict, list]
        - Elemento atual (no meio da cadeia recursiva) de onde são extraídas as `keys`
    - prefix: str
        - Prefixo utilizado para formatar minimamente a hierarquia no `stdout`
        
    Returns
    -------
    - None

    Examples
    --------
    >>> dicionario = {"A": 1, "subdict": {"subdicionario": 15}}
    - A
    - subdict
            - subdicionario
    """
    
    if not isinstance(elemento, dict) and not isinstance(elemento, list):
        return None
    
    novo_prefixo = '\t' + prefix

    if isinstance(elemento, list):
        for item in elemento:
            dict_tree(item, novo_prefixo)

        return None
    
    for key in elemento.keys():
        print(prefix + key)
        dict_tree(elemento[key], novo_prefixo)

def dict_find_target(elemento: Union[dict, list], target: str, lista_targets_found: Optional[list] = None) -> list[Any]:
    """
    Encontra uma `key` específica dentro da hierarquia de dicionários.

    Busca de forma recursiva por todos os dicionários e subdicionários pela `key` definida
    como target e retorna o valor dessa key. No caso de mais de uma key, retorna todos os values
    em uma lista. 

    Parameters
    ----------
    - elemento : Union[dict, list]
        - Elemento atual (no meio da cadeia recursiva) de onde são extraídas as `keys`
    - target: str
        - `Key` definida como alvo da busca recursiva
    - lista_targets_found: Optional[list]
        - Lista de valores associados à `key` target. Não deve ser passada por parâmetro pelo usuário.
        Apenas armazena informação persistida entre iterações da recursão 

    Returns
    -------
    - list[Any]
        - Lista contendo qualquer valor associado à chave. Pode ser de qualquer a depender do dicionário explorado.

    Examples
    --------
    >>> dicionario = {"A": 1, "subdict": {"subdicionario": 15, "A": "Teste"}}
    >>> dict_find_target(dicionario, "A")
    [1, "Teste"]
    """
    
    if lista_targets_found is None:
        lista_targets_found = list()

    if not isinstance(elemento, dict) and not isinstance(elemento, list):
        return lista_targets_found

    if isinstance(elemento, list):
        for item in elemento:
            dict_find_target(item, target, lista_targets_found)

        return lista_targets_found
    
    for key in elemento.keys():
        if key == target:
            lista_targets_found.append(elemento[key])

        dict_find_target(elemento[key], target, lista_targets_found)

    return lista_targets_found

def dict_find_target_parent(elemento: Union[dict, list], target: str, lista_targets_found: Optional[list] = None) -> list[dict]:
    """
    Encontra uma `key` específica dentro da hierarquia de dicionários e retorna seu pai.

    Busca de forma recursiva por todos os dicionários e subdicionários pela `key` definida
    como target e retorna o dicionário dono dessa `key`. No caso de mais de uma `key`, retorna todos os values
    em uma lista. 

    Parameters
    ----------
    - elemento : Union[dict, list]
        - Elemento atual (no meio da cadeia recursiva) de onde são extraídas as `keys`
    - target: str
        - `Key` definida como alvo da busca recursiva
    - lista_targets_found: Optional[list]
        - Lista de valores associados à `key` target. Não deve ser passada por parâmetro pelo usuário.
        Apenas armazena informação persistida entre iterações da recursão 

    Returns
    -------
    - list[dict]
        - Lista contendo os dicionários que possuem a `key` target em suas `keys`.

    Examples
    --------
    >>> dicionario = {"A": 1, "subdict": {"subdicionario": 15, "A": "Teste"}}
    >>> dict_find_target(dicionario, "A")
    [{'A': 1, 'subdict': {'subdicionario': 15, 'A': 'teste'}}, {'subdicionario': 15, 'A': 'teste'}]
    """
    
    if lista_targets_found is None:
        lista_targets_found = list()

    if not isinstance(elemento, dict) and not isinstance(elemento, list):
        return lista_targets_found

    if isinstance(elemento, list):
        for item in elemento:
            dict_find_target_parent(item, target, lista_targets_found)

        return lista_targets_found
    
    for key in elemento.keys():
        if key == target:
            lista_targets_found.append(elemento)

        dict_find_target_parent(elemento[key], target, lista_targets_found)

    return lista_targets_found

if __name__ == "__main__":
    dicionario = {"A": 1, "subdict": {"subdicionario": 15, "A": "teste"}}
    dict_tree(dicionario)
    print(dict_find_target(dicionario, "A"))
    print(dict_find_target_parent(dicionario, "A"))
