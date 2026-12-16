from typing import TYPE_CHECKING

import pyqtgraph as pg
import numpy as np

if TYPE_CHECKING:
    from .graph_controller import GraphController

from ..model import UsData
from ..shared import ScalePolicy, GraphState
from ..view import CustomGraph


class SscanController:
    __slots__ = [
        "controller_grafico", "grafico_amplitudes", "grafico_espessura", "grafico_espessura_morfologico", "tema", "estado",
        "vline", "imagem", "bar",
        "hline_roi_i", "hline_roi_f"
    ]

    DFT_LINE_POS = 0

    def __init__(self, controller_pai: "GraphController", grafico_amplitudes: CustomGraph, grafico_espessura: CustomGraph, grafico_espessura_morfologico: CustomGraph):
        self.controller_grafico: "GraphController" = controller_pai
        self.grafico_amplitudes: CustomGraph = grafico_amplitudes
        self.grafico_espessura: CustomGraph = grafico_espessura
        self.grafico_espessura_morfologico: CustomGraph = grafico_espessura_morfologico

        self.criar_linhas_interativas()

    def set_state(self, estado: GraphState) -> None:
        match(estado):
            case GraphState.INSPECTION:
                self.estado = GraphState.INSPECTION
                self.toggle_linhas_interativas(True)
                self.toggle_linhas_roi(False)

            case GraphState.WIDTH_AMP:
                self.estado = GraphState.WIDTH_AMP
                self.toggle_linhas_interativas(False)
                self.toggle_linhas_roi(False)

            case GraphState.WIDTH_MORPH:
                self.estado = GraphState.WIDTH_MORPH
                self.toggle_linhas_interativas(False)
                self.toggle_linhas_roi(False)

            case GraphState.ROI:
                self.estado = GraphState.ROI
                self.toggle_linhas_interativas(False)
                self.toggle_linhas_roi(True)

            case _:
                raise SystemError("Estado não reconhecido.")

        return None

    def set_x_vline(self, valor: float) -> None:
        self.vline.setValue(valor)

    def get_x_vline(self) -> float:
        return self.vline.value()

    def get_vline(self) -> None:
        return self.vline

    def set_y_hlines_roi(self, valor_inicio: float, valor_fim: float) -> None:
        self.hline_roi_i.setValue(valor_inicio)
        self.hline_roi_f.setValue(valor_fim)

        return None

    def get_y_hlines_roi(self) -> tuple[float]:
        return (self.hline_roi_i.value(), self.hline_roi_f.value())

    def get_hlines_roi(self) -> tuple[pg.InfiniteLine]:
        return (self.hline_roi_i, self.hline_roi_f)

    def get_grafico_amplitudes(self) -> CustomGraph:
        return self.grafico_amplitudes

    def get_grafico_e_espessuraspessura(self) -> CustomGraph:
        return self.grafico_espessura

    def set_levels(self, minimo, maximo):
        if (hasattr(self, "bar")):
            self.bar.setLevels((minimo, maximo))
        return None

    def criar_linhas_interativas(self):
        self.vline = pg.InfiniteLine(pos=self.DFT_LINE_POS, angle=90, movable=True, pen=self.grafico_espessura.get_pen_vermelho(
        ), hoverPen=self.grafico_espessura.get_pen_verde())
        self.hline_roi_i = pg.InfiniteLine(pos=0, angle=0, movable=True, pen=self.grafico_espessura.get_pen_amarelo_dashed(
        ), hoverPen=self.grafico_espessura.get_pen_amarelo_dashed())
        self.hline_roi_f = pg.InfiniteLine(pos=1, angle=0, movable=True, pen=self.grafico_espessura.get_pen_amarelo_dashed(
        ), hoverPen=self.grafico_espessura.get_pen_amarelo_dashed())

    def toggle_linhas_interativas(self, visivel: bool = True) -> None:
        if visivel:
            self.vline.show()

        else:
            self.vline.hide()

        return None

    def toggle_linhas_roi(self, visivel: bool = True) -> None:
        if visivel:
            file_context = self.controller_grafico.controller_pai.context_manager.get_current_context()
            if file_context is None:
                raise SystemError(
                    "A função de RoI não deve ser acessível se não há arquivos carregados")

            lim_superior = file_context.get_data().get_z_axis()[-1]
            self.set_y_hlines_roi(0, lim_superior)
            self.hline_roi_i.show()
            self.hline_roi_f.show()

        else:
            self.hline_roi_i.hide()
            self.hline_roi_f.hide()

        return None

    def display_amplitude(self, usdata: UsData, linha: int, coluna: int) -> None:
        self.clear_grafico()

        imagem, eixo_y, eixo_z = usdata.get_sscan(coluna)
        self.imagem = pg.ImageItem(image=imagem)
        self.imagem.setRect([
            eixo_y[0],
            eixo_z[0],
            eixo_y[-1] - eixo_y[0],
            eixo_z[-1] - eixo_z[0]
        ])

        self.bar = self.grafico_amplitudes.get_color_bar()
        self.bar.setImageItem(self.imagem)
        self.bar.setColorMap(pg.colormap.get("viridis"))
        self.bar.hide()
        self.grafico_amplitudes.addItem(self.imagem)

        self.vline.setValue(eixo_y[linha])
        self.grafico_amplitudes.addItem(self.vline)
        self.grafico_amplitudes.addItem(self.hline_roi_i)
        self.grafico_amplitudes.addItem(self.hline_roi_f)

        return None

    def display_espessura(self, usdata: UsData, coluna: int) -> None:
        self.clear_grafico()

        _, _, espessura = usdata.get_grafico_espessura_vertical(coluna)
        eixo_y = usdata.get_y_axis()
        self.grafico_espessura.plot(
            eixo_y, espessura, pen=self.grafico_espessura.get_pen_foreground())
        self.grafico_espessura.setYRange(min=0, max=np.amax(espessura) * 1.1)
        return None

    def display_espessura_morfologico(self, usdata: UsData, coluna: int) -> None:
        self.clear_grafico()

        contorno_esquerdo, contorno_direito, _ = usdata.get_grafico_espessura_vertical(
            coluna)
        eixo_y = usdata.get_y_axis()

        item_esquerdo = self.grafico_espessura_morfologico.plot(
            contorno_esquerdo, eixo_y, pen=self.grafico_espessura_morfologico.get_pen_foreground())
        item_direito = self.grafico_espessura_morfologico.plot(
            contorno_direito, eixo_y, pen=self.grafico_espessura_morfologico.get_pen_foreground())

        eixo_z = usdata.get_z_axis()
        self.grafico_espessura_morfologico.setXRange(
            min=eixo_z[0], max=eixo_z[-1])

        item_preenchimento = pg.FillBetweenItem(
            item_esquerdo, item_direito, brush=self.grafico_espessura_morfologico.get_brush_foreground())

        self.grafico_espessura_morfologico.addItem(item_preenchimento)

        return None

    def update(self, usdata: UsData, linha: int, coluna: int, graph_state: GraphState, scale_policy=ScalePolicy.FILL):
        self.clear_grafico()

        if scale_policy == ScalePolicy.FILL:
            self.grafico_amplitudes.getViewBox().setAspectLocked(False)
            self.grafico_espessura.getViewBox().setAspectLocked(False)
            self.grafico_espessura_morfologico.getViewBox().setAspectLocked(False)

        elif scale_policy == ScalePolicy.REAL:
            self.grafico_amplitudes.getViewBox().setAspectLocked(True)
            self.grafico_espessura.getViewBox().setAspectLocked(True)
            self.grafico_espessura_morfologico.getViewBox().setAspectLocked(True)

        if graph_state == GraphState.INSPECTION or graph_state == GraphState.ROI:
            self.display_amplitude(usdata, linha, coluna)

        elif graph_state == GraphState.WIDTH_AMP:
            self.display_espessura(usdata, coluna)

        elif graph_state == GraphState.WIDTH_MORPH:
            self.display_espessura_morfologico(usdata, coluna)

        return None

    def clear_grafico(self) -> None:
        self.grafico_espessura.clear()
        self.grafico_amplitudes.clear()
        self.grafico_espessura_morfologico.clear()
