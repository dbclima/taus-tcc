"""
Módulo `utils_h5py.py` que descreve funções auxiliares para manipulação de arquivos baseados
em `HD5F`.
    
Notes
-----
Este módulo foi criado para dar suporte à leitura de arquivos `.nde` que possuem como parte
da sua construção um arquivo `HD5F` contendo informações de amplitude dos A-Scans.
"""

# Bibliotecas Padrão
from typing import Any
import json

# Bibliotecas Instaladas
import h5py

def h5py_tree(file: h5py.File, prefix : str = '- ') -> str:
    """
    Printa a cadeia de `keys` dentro de um arquivo `h5py.File`.

    Função recursiva que itera e printa no `stdout` todas as chaves e valores do `h5py.File`, permeando
    pelos valores associados a cada `keys` anterior e printa todos de forma hierárquica. Construída
    de forma 100% exploratória, pois não é utilizada de fato no modelo final, mas auxiliou a descoberta
    e compreensão da estrutura interna de arquivos `.nde`.

    Parameters
    ----------
    - file : h5py.File
        - Arquivo aberto utilizando a biblioteca h5py pública
    - prefix: str
        - Prefixo utilizado para formatar minimamente a hierarquia no `stdout`
        
    Returns
    -------
    - None

    Examples
    --------
    >>> with h5py.File(arquivo_nde_fmc, 'r') as file:
    >>>     h5py_tree(file)
    - Applications
        - MXU
            - ApplicationInformation
            - BusinessSetup
            - DigitalInputColumnDescriptor
            - EncoderColumnDescriptor
            - GroupColumnCount
            - ModelSetup
            - Preview
            - TFMColumn
            - TfmColumnDescriptor
    - Domain
        - DataGroups
            - 0
                - Datasets
                    - 0
                        - TFM
                            - FiringSource
                            - Status
                            - Value
        - Setup
    """

    try:
        for key in file.keys():
            print(prefix + key)
            h5py_tree(file[key], prefix='    ' + prefix)
    except AttributeError:
        pass
    
    return None

def h5py_find_target(file: h5py.File, target: str, prefix='', lista_caminhos_encontrados=None) -> list[Any]:
    """
    Encontra uma `key` específica dentro da hierarquia do objeto `h5py.File`.

    Busca de forma recursiva pelas `keys` associadas ao objeto a `key` definida
    como target e retorna o valor dessa `key`. No caso de mais de uma `key`, retorna todos os values
    em uma lista. 

    Parameters
    ----------
    - file : h5py.File
        - Arquivo aberto utilizando a biblioteca h5py pública
    - target: str
        - `Key` definida como alvo da busca recursiva
    - lista_targets_found: Optional[list]
        - Lista de valores associados à `key` target. Não deve ser passada por parâmetro pelo usuário.
        Apenas armazena informação persistida entre iterações da recursão 

    Returns
    -------
    - list[Any]
        - Lista contendo qualquer valor associado à chave, o tipo de saída depende do dado.

    Examples
    --------
    >>> with h5py.File(arquivo_nde_fmc, 'r') as file:
    >>>     h5py_find_target(file, "Amplitude")
    array([[[ 2.239822  ,  4.423355  ,  4.116324  , ...,  0.22726321,
            0.44308802,  1.798239  ],
            [ 6.6535444 ,  6.063123  ,  6.459762  , ...,  0.47815755,
            0.3700412 ,  3.5749195 ],
            [ 8.823231  ,  6.809283  ,  4.3305683 , ...,  1.1358494 ,
            0.43519133,  3.1756532 ],
            ...]]]
    """
    if lista_caminhos_encontrados is None:
        lista_caminhos_encontrados = []
    try:
        for key in file.keys():
            new_prefix = prefix + '/' + key
            if key == target:
                lista_caminhos_encontrados.append(new_prefix)
                return lista_caminhos_encontrados
            
            h5py_find_target(file[key], target, prefix=new_prefix, lista_caminhos_encontrados=lista_caminhos_encontrados)
    except AttributeError:
        pass

    return lista_caminhos_encontrados

def h5py_get_json_dict(file: h5py.File) -> dict:
    """
    Extrai `JSON` dentro do arquivo `HD5F`

    Encontra a `key` setup e interpreta a mesma como um `JSON` e a converte para um dicionário

    Parameters
    ----------
    - file : h5py.File
        - Arquivo aberto utilizando a biblioteca h5py pública
        
    Returns
    -------
    - dict
        - Dicionário resultante da conversão do `JSON`

    Examples
    --------
    >>> with h5py.File(arquivo_nde_fmc, 'r') as file:
    >>>     h5py_get_json_dict(file)
    {
        "$schema": "./NDE-FileFormat-Schema-3.3.0.json",
        "version": "3.3.0",
        "scenario": "General Mapping",
        "groups": [
            {
                "id": 0,
                "fmc": {
                    "dataEncodingId": 0,
                    "probeId": 0,
                    "pulse": {
                        "width": 1.0000000000000001e-07,
                        "voltage": 40.0,
                        ...
    }
 
    """
    lista_caminhos = h5py_find_target(file, 'Setup')

    if len(lista_caminhos) == 0:
        print("Setup não encontrado")
        return dict()

    if len(lista_caminhos) > 1:
        print("Mais de um Setup encontrado. Default é utilizar o primeiro.")

    string_setup = file[lista_caminhos[0]][()].decode('utf-8')
    
    return json.loads(string_setup)
