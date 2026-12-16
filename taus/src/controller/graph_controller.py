from typing import TYPE_CHECKING, Optional

import qdarktheme
from PyQt5 import QtWidgets, QtGui
import numpy as np

if TYPE_CHECKING:
    from .main_presenter import MainController

from .ascan_controller import AscanController
from .bscan_controller import BscanController
from .cscan_controller import CscanController
from .sscan_controller import SscanController

from ..model import UsData
from ..shared import (
    Theme,
    GraphState,
    GateType,
    STATUS_BAR_MESSAGE_SEP,
    CscanRule
)

from ..view import CustomGraph, ColorBarGlobal


class GraphController:
    __slots__ = (
        "controller_pai",
        "controller_ascan",
        "controller_bscan",
        "controller_cscan",
        "controller_sscan",
        "color_bar_global",
        "max_color_bar",
        "min_color_bar",
        "scale_policy",
        "short_cut_enter",
        "short_cut_esc",
    )

    DFT_LINE_POS = 0
    DFT_MIN_COLOR_BAR = 0
    DFT_MAX_COLOR_BAR = 100

    def __init__(self, controller_pai: "MainController"):
        self.controller_pai = controller_pai

        self.max_color_bar = self.DFT_MAX_COLOR_BAR
        self.min_color_bar = self.DFT_MIN_COLOR_BAR

        self.controller_ascan: AscanController = AscanController(
            self, self.controller_pai.get_view().get_ascan()
        )

        self.controller_bscan: BscanController = BscanController(
            self,
            self.controller_pai.get_view().get_bscan(),
            self.controller_pai.get_view().get_h_width(),
            self.controller_pai.get_view().get_h_width_morph()
        )

        self.controller_cscan: CscanController = CscanController(
            self, self.controller_pai.get_view().get_cscan())

        self.controller_sscan: SscanController = SscanController(
            self,
            self.controller_pai.get_view().get_sscan(),
            self.controller_pai.get_view().get_v_width(),
            self.controller_pai.get_view().get_v_width_morph()
        )

        self.color_bar_global: ColorBarGlobal = ColorBarGlobal(
            self.controller_pai.get_view().layout_color_bar,
            self.controller_pai.get_view().spin_min_color_bar,
            self.controller_pai.get_view().spin_max_color_bar
        )

        self.color_bar_global.subscribe(self.controller_cscan)
        self.color_bar_global.subscribe(self.controller_sscan)
        self.color_bar_global.subscribe(self.controller_bscan)

        self.configurar_spin_color_bar()
        self.ativar_interatividade(False)
        self.conectar_signals()

    def transpose_ascan(self, status: bool):
        self.controller_ascan.transpose(status)
        self.update_graphs()

    def configurar_spin_color_bar(self) -> None:
        view = self.controller_pai.get_view()

        view.spin_max_color_bar.setValue(self.max_color_bar)
        view.spin_min_color_bar.setValue(self.min_color_bar)
        return None

    def acao_spin_color_bar(
        self,
        low: Optional[int] = None,
        high: Optional[int] = None
    ) -> None:

        min_atual, max_atual = self.color_bar_global.get_limites()

        low = low or min_atual
        high = high or max_atual

        if low > max_atual:
            low = min_atual

        if high < min_atual:
            high = max_atual

        self.color_bar_global.set_limites(low, high)
        return None

    def acao_drag_gate(self, gate_type: GateType) -> None:
        estado_atual = self.controller_ascan.gate_renders[gate_type].getState()
        contexto_atual = self.controller_pai.context_manager.get_current_context()
        pos = estado_atual["pos"]
        p1, p2 = estado_atual["points"]

        p1_absoluto = pos + p1
        p2_absoluto = pos + p2

        if not self.controller_pai.context_manager.is_ascan_transposed():
            contexto_atual.get_data().set_posicao_gate(
                (p1_absoluto[1], p1_absoluto[0]),
                (p2_absoluto[1], p2_absoluto[0]),
                gate_type
            )

        else:
            contexto_atual.get_data().set_posicao_gate(
                (p1_absoluto[0], p1_absoluto[1]),
                (p2_absoluto[0], p2_absoluto[1]),
                gate_type
            )

        regra_cscan = contexto_atual.get_cscan_rule()

        if gate_type in UsData.get_requisitos_regra_cscan(regra_cscan):
            self.update_graphs()

        return None

    def rotina_roi_mode_enter(self) -> None:
        contexto_atual = self.controller_pai.context_manager.get_current_context()

        if contexto_atual is None:
            return SystemError(
                "Não é possivel selecionar RoI se não há arquivos abertos"
            )

        z_i, z_f = self.controller_ascan.get_value_lines_roi()
        self.set_inspection_mode()
        self.controller_pai.context_manager.load_new_context_from_roi(
            contexto_atual, z_i, z_f)
        self.controller_pai.update_interface()

        return None

    def rotina_roi_mode_esc(self) -> None:
        self.set_inspection_mode()
        self.controller_pai.update_interface()

        return None

    def set_roi_mode(self) -> None:
        if self.controller_pai.context_manager.get_current_context() is None:
            self.controller_pai.trigger_warning_message(
                "Can't select RoI when no files are open",
                title="No Files Error"
            )

            return False

        self.controller_ascan.set_state(GraphState.ROI)
        self.controller_bscan.ajustar_configo_ao_graph_state(GraphState.ROI)
        self.controller_cscan.set_state(GraphState.ROI)
        self.controller_sscan.set_state(GraphState.ROI)

        self.short_cut_enter.setEnabled(True)
        self.short_cut_esc.setEnabled(True)

        self.controller_pai.get_view().statusBar().showMessage(
            "Press <ESC> to cancel Selection | Press <ENTER> to open in new Context"
        )

        return None

    def set_inspection_mode(self) -> None:
        self.controller_ascan.set_state(GraphState.INSPECTION)
        self.controller_bscan.ajustar_configo_ao_graph_state(
            GraphState.INSPECTION)
        self.controller_cscan.set_state(GraphState.INSPECTION)
        self.controller_sscan.set_state(GraphState.INSPECTION)

        self.short_cut_enter.setEnabled(False)
        self.short_cut_esc.setEnabled(False)

        self.controller_pai.get_view().statusBar().showMessage("")

        return None

    def set_state(self, estado: GraphState) -> None:
        contexto_atual = self.controller_pai.context_manager.get_current_context()
        contexto_atual.set_graph_state(estado)
        self.controller_bscan.ajustar_configo_ao_graph_state(estado)
        self.controller_sscan.set_state(estado)

    def conectar_signals(self) -> None:
        self.controller_pai.get_view().spin_max_color_bar.valueChanged.connect(
            lambda valor: self.acao_spin_color_bar(high=valor)
        )
        self.controller_pai.get_view().spin_min_color_bar.valueChanged.connect(
            lambda valor: self.acao_spin_color_bar(low=valor)
        )

        dict_gate_renders = self.controller_ascan.gate_renders

        dict_gate_renders[GateType.GATE_A].sigRegionChangeFinished.connect(
            lambda: self.acao_drag_gate(GateType.GATE_A)
        )
        dict_gate_renders[GateType.GATE_B].sigRegionChangeFinished.connect(
            lambda: self.acao_drag_gate(GateType.GATE_B)
        )
        dict_gate_renders[GateType.GATE_I].sigRegionChangeFinished.connect(
            lambda: self.acao_drag_gate(GateType.GATE_I)
        )

        self.controller_bscan.get_vline().sigDragged.connect(
            lambda: self.acao_drag_x(self.controller_bscan.get_x_vline())
        )
        self.controller_cscan.get_vline().sigDragged.connect(
            lambda: self.acao_drag_x(self.controller_cscan.get_x_vline())
        )
        self.controller_cscan.get_hline().sigDragged.connect(
            lambda: self.acao_drag_y(self.controller_cscan.get_y_hline())
        )
        self.controller_sscan.get_vline().sigDragged.connect(
            lambda: self.acao_drag_y(self.controller_sscan.get_x_vline())
        )

        self.controller_pai.get_view().action_roi.triggered.connect(
            lambda: self.set_roi_mode()
        )
        self.controller_bscan.get_hlines_roi()[0].sigDragged.connect(
            lambda: self.acao_drag_roi(
                self.controller_bscan.get_y_hlines_roi()
            )
        )
        self.controller_bscan.get_hlines_roi()[1].sigDragged.connect(
            lambda: self.acao_drag_roi(
                self.controller_bscan.get_y_hlines_roi()
            )
        )
        self.controller_sscan.get_hlines_roi()[0].sigDragged.connect(
            lambda: self.acao_drag_roi(
                self.controller_sscan.get_y_hlines_roi()
            )
        )
        self.controller_sscan.get_hlines_roi()[1].sigDragged.connect(
            lambda: self.acao_drag_roi(
                self.controller_sscan.get_y_hlines_roi()
            )
        )
        self.controller_ascan.get_lines_roi()[0].sigDragged.connect(
            lambda: self.acao_drag_roi(
                self.controller_ascan.get_value_lines_roi()
            )
        )
        self.controller_ascan.get_lines_roi()[1].sigDragged.connect(
            lambda: self.acao_drag_roi(
                self.controller_ascan.get_value_lines_roi()
            )
        )

        self.controller_ascan.grafico.sig_mouse_moved.connect(
            lambda mouse_info: self.append_mouse_info("A-Scan", mouse_info)
        )
        self.controller_bscan.grafico_amplitudes.sig_mouse_moved.connect(
            lambda mouse_info: self.append_mouse_info("B-Scan", mouse_info)
        )
        self.controller_cscan.grafico.sig_mouse_moved.connect(
            lambda mouse_info: self.append_mouse_info("C-Scan", mouse_info)
        )
        self.controller_sscan.grafico_amplitudes.sig_mouse_moved.connect(
            lambda mouse_info: self.append_mouse_info("D-Scan", mouse_info)
        )

        self.short_cut_enter = QtWidgets.QShortcut(
            QtGui.QKeySequence("Return"), self.controller_pai.get_view()
        )

        self.short_cut_enter.activated.connect(
            lambda: self.rotina_roi_mode_enter()
        )
        self.short_cut_enter.setEnabled(False)

        self.short_cut_esc = QtWidgets.QShortcut(
            QtGui.QKeySequence("Escape"), self.controller_pai.get_view()
        )

        self.short_cut_esc.activated.connect(
            lambda: self.rotina_roi_mode_esc()
        )
        self.short_cut_esc.setEnabled(False)

    def append_mouse_info(
            self,
            nome_grafico: str,
            mouse_info: tuple[float, float]
    ) -> None:
        mensagem_anterior = self.controller_pai.get_view().statusBar().currentMessage()

        if (STATUS_BAR_MESSAGE_SEP) in mensagem_anterior:
            mensagem_anterior = mensagem_anterior.split(
                STATUS_BAR_MESSAGE_SEP)[0]

        mensagem_atual = mensagem_anterior + \
            f"{STATUS_BAR_MESSAGE_SEP} {nome_grafico}: (x; y) = ({mouse_info[0]:>9.3f};{mouse_info[1]:>9.3f})"
        self.controller_pai.get_view().statusBar().showMessage(mensagem_atual)

        return None

    def acao_drag_x(self, x: float) -> None:
        contexto = self.controller_pai.context_manager.get_current_context()
        eixo_x = contexto.get_data().get_x_axis()

        if x < eixo_x[0]:
            x = eixo_x[0]

        elif x > eixo_x[-1]:
            x = eixo_x[-1]

        self.controller_pai.context_manager.get_current_context(
        ).set_col(np.argmin(np.abs(eixo_x - x)))

        self.controller_cscan.set_x_vline(x)
        self.controller_bscan.set_x_vline(x)

        us_data = contexto.get_data()
        linha = contexto.get_row()
        coluna = contexto.get_col()
        graph_state = contexto.get_graph_state()
        scale_policy = self.controller_pai.context_manager.get_scale_policy()

        self.controller_ascan.update(us_data, linha, coluna)
        self.controller_sscan.update(
            us_data, linha, coluna, graph_state, scale_policy
        )
        self.color_bar_global.notify(self.color_bar_global.get_limites())

    def acao_drag_y(self, y: float) -> None:
        contexto = self.controller_pai.context_manager.get_current_context()
        eixo_y = contexto.get_data().get_y_axis()

        if y < eixo_y[0]:
            y = eixo_y[0]

        elif y > eixo_y[-1]:
            y = eixo_y[-1]

        self.controller_pai.context_manager.get_current_context(
        ).set_row(np.argmin(np.abs(eixo_y - y)))

        self.controller_cscan.set_y_hline(y)
        self.controller_sscan.set_x_vline(y)

        us_data = contexto.get_data()
        linha = contexto.get_row()
        coluna = contexto.get_col()
        graph_state = contexto.get_graph_state()
        scale_policy = self.controller_pai.context_manager.get_scale_policy()

        self.controller_ascan.update(us_data, linha, coluna)
        self.controller_bscan.update(
            us_data, linha, coluna, graph_state, scale_policy
        )

        self.color_bar_global.notify(self.color_bar_global.get_limites())

    def acao_drag_roi(self, limites: tuple[float]) -> None:
        z_min, z_max = limites

        if z_min < 0:
            z_min = 0

        if z_max < 0:
            z_max = 0

        maximo_inspecao = self.controller_pai.context_manager.get_current_context(
        ).data.get_z_axis()[-1]
        if z_min > maximo_inspecao:
            z_min = maximo_inspecao

        if z_max > maximo_inspecao:
            z_max = maximo_inspecao

        self.controller_bscan.set_y_hlines_roi(
            min(z_min, z_max), max(z_min, z_max))
        self.controller_sscan.set_y_hlines_roi(
            min(z_min, z_max), max(z_min, z_max))
        self.controller_ascan.set_lines_roi(
            min(z_min, z_max), max(z_min, z_max))

        return None

    def ativar_interatividade(self, status: bool):
        self.controller_pai.get_view().spin_max_color_bar.setEnabled(status)
        self.controller_pai.get_view().spin_min_color_bar.setEnabled(status)
        self.color_bar_global.ativar(status)

    def ajustar_regra_cscan(self, regra_cscan: CscanRule) -> None:
        if regra_cscan in CscanRule.get_regras_espessura():
            self.color_bar_global.unsubscribe(self.controller_cscan)
            self.controller_cscan.grafico.color_bar.show()
            self.controller_cscan.grafico.color_bar.show()
            self.controller_cscan.grafico.color_bar.show()

        else:
            self.color_bar_global.subscribe(self.controller_cscan)
            self.controller_cscan.grafico.color_bar.hide()

        return None

    def update_graphs(self) -> None:
        contexto_atual = self.controller_pai.context_manager.get_current_context()
        if contexto_atual is None:
            return None

        us_data = contexto_atual.get_data()
        linha = contexto_atual.get_row()
        coluna = contexto_atual.get_col()
        scale_policy = self.controller_pai.context_manager.get_scale_policy()
        regra_cscan = contexto_atual.get_cscan_rule()
        graph_state = contexto_atual.get_graph_state()

        self.ativar_interatividade(True)
        self.controller_ascan.update(us_data, linha, coluna)
        self.controller_bscan.update(
            us_data, linha, coluna, graph_state, scale_policy
        )
        self.controller_cscan.update(
            us_data, linha, coluna, scale_policy, regra_cscan
        )
        self.controller_sscan.update(
            us_data, linha, coluna, graph_state, scale_policy
        )
        self.color_bar_global.notify(self.color_bar_global.get_limites())

    def clear_graphs(self) -> None:
        self.controller_ascan.clear_grafico()
        self.controller_bscan.clear_grafico()
        self.controller_cscan.clear_grafico()
        self.controller_sscan.clear_grafico()

    def set_tema(self, tema: Theme) -> None:
        if tema not in Theme:
            return None

        CustomGraph.mudar_tema(tema)

        if tema == Theme.DARK:
            str_tema = "dark"
        elif tema == Theme.LIGHT:
            str_tema = "light"
        else:
            assert False, "Erro Tema Inválido"

        qdarktheme.setup_theme(str_tema)

        return None

    def reset_roi_ascan(self) -> None:
        self.controller_ascan.reset_roi()
