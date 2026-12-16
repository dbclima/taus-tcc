from typing import TYPE_CHECKING

import pyqtgraph as pg

if TYPE_CHECKING:
    from .graph_controller import GraphController

from ..model import UsData
from ..shared import (
    ScalePolicy,
    GraphState,
    CscanRule,
    DFT_GRAPH_STATE,
)
from ..view import CustomGraph


class CscanController:
    __slots__ = [
        "controller_grafico",
        "grafico",
        "estado",
        "vline",
        "hline",
        "imagem",
        "bar"
    ]

    DFT_LINE_POS = 0

    def __init__(
        self,
        controller_pai: "GraphController",
        grafico: CustomGraph
    ):
        self.controller_grafico: "GraphController" = controller_pai
        self.grafico: CustomGraph = grafico

        self.criar_linhas_interativas()
        self.set_state(DFT_GRAPH_STATE)

    def set_state(self, estado: GraphState) -> None:
        match(estado):
            case GraphState.INSPECTION:
                self.estado = GraphState.INSPECTION
                self.toggle_linhas_interativas(True)

            case GraphState.WIDTH_AMP:
                self.estado = GraphState.WIDTH_AMP
                self.toggle_linhas_interativas(True)

            case GraphState.WIDTH_MORPH:
                self.estado = GraphState.WIDTH_MORPH
                self.toggle_linhas_interativas(True)

            case GraphState.ROI:
                self.estado = GraphState.ROI
                self.toggle_linhas_interativas(False)

            case _:
                raise SystemError("Estado não reconhecido.")

        return None

    def set_x_vline(self, valor: float) -> None:
        self.vline.setValue(valor)

    def get_x_vline(self) -> float:
        return self.vline.value()

    def get_vline(self) -> None:
        return self.vline

    def set_y_hline(self, valor: float) -> None:
        self.hline.setValue(valor)

    def get_y_hline(self) -> float:
        return self.hline.value()

    def get_hline(self) -> None:
        return self.hline

    def get_grafico(self) -> CustomGraph:
        return self.grafico

    def set_levels(self, minimo, maximo):
        if (hasattr(self, "bar")):
            self.bar.setLevels((minimo, maximo))
        return None

    def criar_linhas_interativas(self):
        self.vline = pg.InfiniteLine(
            pos=self.DFT_LINE_POS,
            angle=90,
            movable=True,
            pen=self.grafico.get_pen_vermelho(),
            hoverPen=self.grafico.get_pen_verde()
        )

        self.hline = pg.InfiniteLine(
            pos=self.DFT_LINE_POS,
            angle=0,
            movable=True,
            pen=self.grafico.get_pen_vermelho(),
            hoverPen=self.grafico.get_pen_verde()
        )

    def toggle_linhas_interativas(self, visivel: bool = True) -> None:
        if visivel:
            self.vline.show()
            self.hline.show()

        else:
            self.vline.hide()
            self.hline.hide()

        return None

    def update(
            self,
            us_data: UsData,
            linha: int,
            coluna: int,
            scale_policy: ScalePolicy.FILL,
            regra_cscan: CscanRule
    ):
        # Plot do Cscan
        if scale_policy == ScalePolicy.FILL:
            self.grafico.getViewBox().setAspectLocked(False)
        if scale_policy == ScalePolicy.REAL:
            self.grafico.getViewBox().setAspectLocked(True)

        self.grafico.clear()

        imagem, eixo_x, eixo_y = us_data.get_cscan(regra_cscan)
        self.imagem = pg.ImageItem(image=imagem.T)
        self.imagem.setRect(
            [
                eixo_x[0],
                eixo_y[0],
                eixo_x[-1] - eixo_x[0],
                eixo_y[-1] - eixo_y[0]
            ]
        )

        self.bar = self.grafico.get_color_bar()
        self.bar.setImageItem(self.imagem)
        self.bar.setColorMap(pg.colormap.get("viridis"))
        # self.bar.hide()
        self.grafico.addItem(self.imagem)

        self.vline.setValue(eixo_x[coluna])
        self.grafico.addItem(self.vline)

        self.hline.setValue(eixo_y[linha])
        self.grafico.addItem(self.hline)

    def clear_grafico(self) -> None:
        self.grafico.clear()
