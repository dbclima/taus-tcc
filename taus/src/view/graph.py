"""
Módulo `graph.py` que descreve o visual unificado dos gráficos do software.

Classes
---------
- CustomGraph
    - Classe base para a criação dos plots da interface
"""

import pyqtgraph as pg
from typing import Optional
from PyQt5 import QtGui, QtCore

from typing import Self

from ..shared import Theme


class CustomGraph(pg.PlotWidget):
    """
       Classe que herda de PlotWidget, customizando vários aspectos para obter
       um visual unificado e coerente
    """
    THEMES = {
        Theme.LIGHT: {
            "background": "#F8F9FA",        # Branco
            "text": "#202124",              # Preto
            "pen1": pg.mkPen("#0000FF", width=2),   # Azul
            "pen2": pg.mkPen("#FF0000", width=2),   # Vermelho
            "pen3": pg.mkPen("#22B14C", width=2),   # Verde Escuro
            "pen4": pg.mkPen(                       # Amarelo Escuro - Dashed
                "#FFC500",
                width=4,
                style=QtCore.Qt.DashLine
            ),
            "pen5": pg.mkPen("#FFC500", width=2),   # Amarelo Escuro
            "pen6": pg.mkPen("#202124", width=2),   # Branco
            "brush1": pg.mkBrush(36, 37, 40, 64),   # Brush Branco
            "grid": 50,
        },
        Theme.DARK: {
            "background": "#202124",    # Preto
            "text": "#F8F9FA",          # Branco
            "pen1": pg.mkPen("#00A2E8", width=2),   # Azul Claro
            "pen2": pg.mkPen("#FF0000", width=2),   # Vermelho
            "pen3": pg.mkPen("#00FF00", width=2),   # Verde
            "pen4": pg.mkPen(                       # Amarelo - Dashed
                "#FFF200",
                width=4,
                style=QtCore.Qt.DashLine
            ),
            "pen5": pg.mkPen("#FFF200", width=2),   # Amarelo
            "pen6": pg.mkPen("#F8F9FA", width=2),   # Preto
            "brush1": pg.mkBrush(                   # Brush Preto
                248, 249, 250, 64
            ),
            "grid": 50,
        },
    }

    GRAFICOS: list[Self] = list()

    sig_mouse_moved = QtCore.pyqtSignal(tuple)

    def __init__(
            self,
            titulo,
            janela_livre: bool = False,
            inverter_y: bool = True,
            x_label: Optional[str] = None,
            y_label: Optional[str] = None,
            *args,
            **kwargs
    ):
        super().__init__(*args, **kwargs)
        self.GRAFICOS.append(self)
        self.tema: Theme = Theme.LIGHT

        if titulo:
            self.formatar_titulo(titulo)

        if x_label is not None:
            self.configurar_eixo_x(x_label)

        if y_label is not None:
            self.configurar_eixo_y(y_label)

        self.getPlotItem().showGrid(True, True)
        self.getPlotItem().setContentsMargins(5, 0, 20, 5)
        self.getPlotItem().getViewBox().setDefaultPadding(0)
        self.inverter_y(inverter_y)
        self.proxy = pg.SignalProxy(
            self.scene().sigMouseMoved, rateLimit=60, slot=self.leitura_mouse
        )

        if not janela_livre:
            self.getPlotItem().getViewBox().setMouseEnabled(x=False, y=False)

        self.imagem_vazia = pg.ImageItem()
        self.color_bar: pg.ColorBarItem = self.getPlotItem().addColorBar(
            self.imagem_vazia
        )
        self.color_bar.hide()

        self.set_tema(self.tema)

    def inverter_y(self, status: bool) -> None:
        self.getPlotItem().getViewBox().invertY(status)

    def leitura_mouse(self, evento) -> None:
        pos = evento[0]

        if self.sceneBoundingRect().contains(pos):
            mouse = self.getPlotItem().vb.mapSceneToView(pos)

        try:
            x = mouse.x()
            y = mouse.y()

        except UnboundLocalError:
            # Exceção pode ser ignorada, pois só é ativa quando estamos
            # segurando algum elemento do grafico e tentamos arrastar para fora
            # do mesmo. Esse caso já é tratado no código
            return None

        self.sig_mouse_moved.emit((x, y))

        return None

    def get_pen_azul(self) -> QtGui.QPen:
        """
        Retorna a caneta de cor azul utilizada para plottagem, levando em
        consideração o tema da interface.

        Returns
        -------
        - QtGui.QPen
            - Caneta com a cor requisitada

        Examples
        --------
        >>> grafico = CustomGraph()
        >>> grafico.get_pen_azul()
        <PyQt5.QtGui.QPen object at 0x000001BAE60FA180>
        """
        return self.THEMES[self.tema]['pen1']

    def get_pen_vermelho(self) -> QtGui.QPen:
        """
        Retorna a caneta de cor vermelha utilizada para plottagem, levando em
        consideração o tema da interface.

        Returns
        -------
        - QtGui.QPen
            - Caneta com a cor requisitada

        Examples
        --------
        >>> grafico = CustomGraph()
        >>> grafico.get_pen_vermelho()
        <PyQt5.QtGui.QPen object at 0x000001BAE60FA180>
        """
        return self.THEMES[self.tema]['pen2']

    def get_pen_verde(self) -> QtGui.QPen:
        """
        Retorna a caneta de cor verde utilizada para plottagem, levando em
        consideração o tema da interface.

        Returns
        -------
        - QtGui.QPen
            - Caneta com a cor requisitada

        Examples
        --------
        >>> grafico = CustomGraph()
        >>> grafico.get_pen_verde()
        <PyQt5.QtGui.QPen object at 0x000001BAE60FA180>
        """
        return self.THEMES[self.tema]['pen3']

    def get_pen_amarelo_dashed(self) -> QtGui.QPen:
        return self.THEMES[self.tema]['pen4']

    def get_pen_amarelo(self) -> QtGui.QPen:
        return self.THEMES[self.tema]['pen5']

    def get_pen_foreground(self) -> QtGui.QPen:
        return self.THEMES[self.tema]['pen6']

    def get_brush_foreground(self) -> QtGui.QPen:
        return self.THEMES[self.tema]['brush1']

    def get_color_bar(self) -> pg.ColorBarItem:
        return self.color_bar

    def formatar_titulo(self, titulo: str) -> None:
        titulo_formatado = \
            f"""<span style="font-size: 16pt; font-weight: bold; font-family: Arial">{titulo}</span>"""
        self.getPlotItem().setTitle(titulo_formatado)

    def set_tema(self, tema: Theme):
        self.tema = tema

        # Aplica a cor de fundo
        self.setBackground(self.THEMES[tema]['background'])

        # Acessa os eixos e aplica cor ao texto dos ticks e labels
        for eixo in ['left', 'bottom']:
            axis = self.getPlotItem().getAxis(eixo)
            axis.setTextPen(self.THEMES[tema]['text'])
            axis.setPen(self.THEMES[tema]['text'])
            axis.setGrid(self.THEMES[tema]['grid'])

        # Aplica cor ao título do gráfico (se houver)
        titulo = self.getPlotItem().titleLabel
        if titulo is not None:
            titulo.setText(
                titulo.text,  # preserva o texto atual
                color=self.THEMES[tema]['text']
            )

    def configurar_eixo_x(self, x_label: str) -> None:
        eixo = self.getPlotItem().getAxis("bottom")
        eixo.setLabel(
            f"""<span style="font-size: 8pt; font-family: Arial">{x_label}</span>"""
        )
        return None

    def configurar_eixo_y(self, y_label: str) -> None:
        eixo = self.getPlotItem().getAxis("left")
        eixo.setLabel(
            f"""<span style="font-size: 8pt; font-family: Arial">{y_label}</span>"""
        )

        return None

    def transpor_labels_eixos(self) -> None:
        eixo_x = self.getPlotItem().getAxis("bottom")
        label_eixo_x = eixo_x.labelString()
        label_eixo_x = label_eixo_x[:label_eixo_x.find("]") + 1]

        eixo_y = self.getPlotItem().getAxis("left")
        label_eixo_y = eixo_y.labelString()
        label_eixo_y = label_eixo_y[:label_eixo_y.find("]") + 1]

        eixo_x.setLabel(label_eixo_y)
        eixo_y.setLabel(label_eixo_x)

        return None

    # Continuar daqui
    def set_x_label(self, label) -> None:
        eixo_x = self.getPlotItem().getAxis("bottom")

    @classmethod
    def mudar_tema(cls, tema: Theme) -> None:
        for grafico in cls.GRAFICOS:
            grafico.set_tema(tema)
