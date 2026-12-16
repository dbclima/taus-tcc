from typing import TYPE_CHECKING, Optional, Any

import pyqtgraph as pg
import numpy as np

if TYPE_CHECKING:
    from .graph_controller import GraphController

from ..model import UsData
from ..shared import GraphState, DFT_GRAPH_STATE, GateType
from ..view import CustomGraph


class AscanController:
    def __init__(self, controller_pai: "GraphController", grafico: CustomGraph):
        self.controller_grafico = controller_pai
        self.grafico: CustomGraph = grafico

        self.gate_renders: dict[GateType, pg.LineSegmentROI] = {}
        self.gate_render_state: dict[GateType, Optional[dict[Any]]] = {}

        self.criar_gate_renders_interativos()
        self.criar_linhas_interativas()
        self.reset_estado_gates()
        self.set_state(DFT_GRAPH_STATE)

    def reset_estado_gates(self) -> None:
        self.gate_render_state[GateType.GATE_A] = None
        self.gate_render_state[GateType.GATE_B] = None
        self.gate_render_state[GateType.GATE_I] = None

        return None

    def transpose(self, status: bool) -> None:
        self.grafico.getPlotItem().getViewBox().invertY(not status)

        self.grafico.transpor_labels_eixos()

        if status:
            angle = 90
        else:
            angle = 0

        z_i = self.line_roi_i.value()
        z_f = self.line_roi_f.value()

        self.line_roi_i.setAngle(angle)
        self.line_roi_f.setAngle(angle)

        self.line_roi_i.setValue(z_i)
        self.line_roi_f.setValue(z_f)

        self.reset_estado_gates()
        return None

    def set_lines_roi(self, valor_inicio: float, valor_fim: float) -> None:
        self.line_roi_i.setValue(valor_inicio)
        self.line_roi_f.setValue(valor_fim)

        return None

    def get_lines_roi(self) -> tuple[pg.InfiniteLine]:
        return (self.line_roi_i, self.line_roi_f)

    def get_value_lines_roi(self) -> tuple[float]:
        return (self.line_roi_i.value(), self.line_roi_f.value())

    def toggle_gate_renders(self, visivel: bool = True) -> None:
        if not hasattr(self.controller_grafico.controller_pai, "context_manager"):
            return None

        gates_ativos = self.controller_grafico.controller_pai.context_manager.get_current_context().data.gates.keys()

        if visivel:
            for tipo_gate in gates_ativos:
                self.gate_renders[tipo_gate].show()

        else:
            for tipo_gate in gates_ativos:
                self.gate_renders[tipo_gate].hide()

        return None

    def toggle_linhas_roi(self, visivel: bool = True) -> None:
        if visivel:
            file_context = self.controller_grafico.controller_pai.context_manager.get_current_context()

            if file_context is None:
                raise SystemError(
                    "A função de RoI não deve ser acessível se não há arquivos carregados")

            lim_superior = file_context.get_data().get_z_axis()[-1]

            self.set_lines_roi(0, lim_superior)

            self.line_roi_i.show()
            self.line_roi_f.show()

        else:
            self.line_roi_i.hide()
            self.line_roi_f.hide()

        return None

    def set_state(self, estado: GraphState) -> None:
        match(estado):
            case GraphState.INSPECTION:
                self.estado = GraphState.INSPECTION
                self.toggle_gate_renders(True)
                self.toggle_linhas_roi(False)

            case GraphState.WIDTH_AMP:
                self.estado = GraphState.WIDTH_AMP
                self.toggle_gate_renders(True)
                self.toggle_linhas_roi(False)

            case GraphState.WIDTH_MORPH:
                self.estado = GraphState.WIDTH_MORPH
                self.toggle_gate_renders(True)
                self.toggle_linhas_roi(False)

            case GraphState.ROI:
                self.estado = GraphState.ROI
                self.toggle_gate_renders(False)
                self.toggle_linhas_roi(True)

            case _:
                raise SystemError("Estado não reconhecido.")

        return None

    def criar_gate_renders_interativos(self) -> None:
        cores_gate = {
            GateType.GATE_A: self.grafico.get_pen_vermelho(),
            GateType.GATE_B: self.grafico.get_pen_verde(),
            GateType.GATE_I: self.grafico.get_pen_amarelo(),
        }

        for gate, cor in cores_gate.items():
            self.gate_renders[gate] = pg.LineSegmentROI(
                positions=([0, 0], [0, 0.01]),
                pen=cor,
                hoverPen=cor,
                handlePen=cor,
                handleHoverPen=cor,
                movable=True
            )

        self.gate_renders[GateType.GATE_A].sigRegionChanged.connect(
            lambda: self.ajustar_angulacao(GateType.GATE_A))
        self.gate_renders[GateType.GATE_B].sigRegionChanged.connect(
            lambda: self.ajustar_angulacao(GateType.GATE_B))
        self.gate_renders[GateType.GATE_I].sigRegionChanged.connect(
            lambda: self.ajustar_angulacao(GateType.GATE_I))

        return None

    def criar_linhas_interativas(self) -> None:
        self.line_roi_i = pg.InfiniteLine(pos=0, angle=0, movable=True, pen=self.grafico.get_pen_amarelo_dashed(
        ), hoverPen=self.grafico.get_pen_amarelo_dashed())
        self.line_roi_f = pg.InfiniteLine(pos=1, angle=0, movable=True, pen=self.grafico.get_pen_amarelo_dashed(
        ), hoverPen=self.grafico.get_pen_amarelo_dashed())

        return None

    def get_grafico(self) -> CustomGraph:
        return self.grafico

    def update(self, us_data: UsData, linha: int, coluna: int):
        # Ajusta a imagem do gráfico para casar com o plot
        # self.grafico.getViewBox().enableAutoRange()

        main_controller = self.controller_grafico.controller_pai
        contexto_atual = main_controller.context_manager.get_current_context()

        # Estica um dos eixos para até o 100
        if not main_controller.context_manager.is_ascan_transposed():
            # self.grafico.getViewBox().setXRange(0, 100)
            pass
        else:
            # self.grafico.getViewBox().setYRange(0, 100)
            # self.grafico.getViewBox().setYRange(290, 760)
            pass

        self.grafico.clear()

        gates_ativos = list(
            contexto_atual.data.gates.keys()
        )

        for gate_tipo in gates_ativos:
            estado = self.gate_renders[gate_tipo].getState()
            if self.gate_render_state[gate_tipo] is None:
                gate_x, gate_y = us_data.get_gate_plot(gate_tipo)
                estado["pos"] = pg.Point(0, 0)

                if not main_controller.context_manager.is_ascan_transposed():
                    estado["points"] = [
                        pg.Point(gate_y[0], gate_x[0]),
                        pg.Point(gate_y[1], gate_x[1])
                    ]

                else:
                    estado["points"] = [
                        pg.Point(gate_x[0], gate_y[0]),
                        pg.Point(gate_x[1], gate_y[1])
                    ]

                self.gate_render_state[gate_tipo] = {
                    'pos': estado["pos"],
                    'points': estado["points"],
                }

            else:
                estado["points"] = self.gate_render_state[gate_tipo]["points"]
                estado["pos"] = self.gate_render_state[gate_tipo]["pos"]

            self.gate_renders[gate_tipo].blockSignals(True)
            self.gate_renders[gate_tipo].setState(estado)
            self.gate_renders[gate_tipo].update()
            self.gate_renders[gate_tipo].blockSignals(False)

            self.grafico.addItem(self.gate_renders[gate_tipo])

        amplitudes, eixo = us_data.get_ascan(linha, coluna)

        if main_controller.context_manager.is_ascan_transposed():

            self.grafico.plot(
                eixo,
                amplitudes,
                pen=self.grafico.get_pen_azul()
            )

        else:
            self.grafico.plot(amplitudes, eixo,
                              pen=self.grafico.get_pen_azul())

        self.grafico.addItem(self.line_roi_i)
        self.grafico.addItem(self.line_roi_f)
        return None

    def ajustar_angulacao(self, tipo_gate: GateType) -> None:
        estado = self.gate_renders[tipo_gate].getState()

        # Pontos relativos (ao corpo)
        p1_local, p2_local = estado['points']

        main_controller = self.controller_grafico.controller_pai

        # Se apenas a posição mudou, é translação
        if estado['points'] != self.gate_render_state[tipo_gate]['points']:
            # Movimento de redimensionamento
            if not main_controller.context_manager.is_ascan_transposed():
                p1_local.setX(
                    self.gate_render_state[tipo_gate]["points"][0].x())
                p2_local.setX(
                    self.gate_render_state[tipo_gate]["points"][1].x())
                estado['points'] = p1_local, p2_local

            else:
                p1_local.setY(
                    self.gate_render_state[tipo_gate]["points"][0].y())
                p2_local.setY(
                    self.gate_render_state[tipo_gate]["points"][1].y())
                estado['points'] = p1_local, p2_local

            self.gate_renders[tipo_gate].blockSignals(True)
            self.gate_renders[tipo_gate].setState(estado)
            self.gate_renders[tipo_gate].blockSignals(False)

        # Atualiza para a próxima chamada
        self.gate_render_state[tipo_gate] = {
            'pos': estado["pos"],
            'points': estado["points"],
        }

        return None

    def clear_grafico(self) -> None:
        self.grafico.clear()
        self.reset_roi()

    def reset_roi(self) -> None:
        for tipo_gate in self.gate_render_state.keys():
            self.gate_render_state[tipo_gate] = None

        return None
