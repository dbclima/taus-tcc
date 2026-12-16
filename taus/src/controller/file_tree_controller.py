from typing import TYPE_CHECKING, List


from PyQt5 import QtWidgets
from PyQt5.QtCore import Qt

if TYPE_CHECKING:
    from .main_presenter import MainController

from .context_manager import FileContext


class FileTreeController:
    __slots__ = (
        "controller_pai", "arvore_arquivos"
    )

    def __init__(self, controller_pai: "MainController"):
        self.controller_pai = controller_pai
        self.arvore_arquivos: QtWidgets.QTreeWidget = self.controller_pai.get_view().arvore_arquivos

        self.conectar_signals()

    def get_item_index(self, item: QtWidgets.QTreeWidgetItem) -> int:
        lista_arquivos = []

        for i in range(self.arvore_arquivos.topLevelItemCount()):
            pasta = self.arvore_arquivos.topLevelItem(i)

            for j in range(pasta.childCount()):
                lista_arquivos.append(pasta.child(j))

        return lista_arquivos.index(item)

    def editar_label_celula(self, item: QtWidgets.QTreeWidgetItem, _: int):
        idx = self.get_item_index(item)
        self.controller_pai.context_manager.get_context_by_id(idx).set_name(item.text(0))

    def contexto_selecionado(self, item: QtWidgets.QTreeWidgetItem, _: int):
        lista_top_level = [self.arvore_arquivos.topLevelItem(i) for i in range(self.arvore_arquivos.topLevelItemCount())]
        if item in lista_top_level:
            self.controller_pai.get_view().botao_carregar_contexto.setEnabled(False)
            self.controller_pai.get_view().botao_delete_contexto.setEnabled(False)
        else:
            self.controller_pai.get_view().botao_carregar_contexto.setEnabled(True)
            self.controller_pai.get_view().botao_delete_contexto.setEnabled(True)

        return None

    def trocar_contexto(self) -> None:
        itens_selecionados = self.arvore_arquivos.selectedItems()
        
        if len(itens_selecionados) > 1:
            return None
        
        item = self.arvore_arquivos.selectedItems()[0]
        idx = self.get_item_index(item)
        self.controller_pai.trocar_contexto(idx)
        self.controller_pai.get_view().botao_carregar_contexto.setEnabled(False)
        self.controller_pai.get_view().botao_delete_contexto.setEnabled(False)

        return None
    
    def remover_contexto(self) -> None:
        itens_selecionados = self.arvore_arquivos.selectedItems()
        
        if len(itens_selecionados) > 1:
            return None
        
        item = self.arvore_arquivos.selectedItems()[0]
        idx = self.get_item_index(item)
        self.controller_pai.remover_contexto(idx)
        self.controller_pai.get_view().botao_carregar_contexto.setEnabled(False)
        self.controller_pai.get_view().botao_delete_contexto.setEnabled(False)

        return None

    def conectar_signals(self) -> None:
        self.arvore_arquivos.itemChanged.connect(lambda x, y: self.editar_label_celula(x, y))
        self.arvore_arquivos.itemClicked.connect(lambda x, y: self.contexto_selecionado(x, y))

        self.controller_pai.get_view().botao_carregar_contexto.clicked.connect(lambda: self.trocar_contexto())
        self.controller_pai.get_view().botao_delete_contexto.clicked.connect(lambda: self.remover_contexto())
        return None

    def atualizar_arvore_arquivos(self, lista_contextos: List[FileContext]) -> None:
        self.arvore_arquivos.clear()

        pastas = [self.arvore_arquivos.topLevelItem(i).text(0) for i in range(self.arvore_arquivos.topLevelItemCount())]
        i = 0
        
        for contexto in lista_contextos:
            nome_arquivo_origem = contexto.file_path.name
            if nome_arquivo_origem not in pastas:
                item = QtWidgets.QTreeWidgetItem(self.arvore_arquivos, [nome_arquivo_origem])
                pastas.append(nome_arquivo_origem)

            celula = QtWidgets.QTreeWidgetItem(self.arvore_arquivos.topLevelItem(pastas.index(nome_arquivo_origem)), [contexto.name])
            celula.setFlags(celula.flags() | Qt.ItemIsEditable)
            i += 1
        return None
