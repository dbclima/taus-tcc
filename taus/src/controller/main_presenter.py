from pathlib import Path

from PyQt5.QtWidgets import QFileDialog, QMessageBox, QAction
from ..view import JanelaAplicacao
from ..shared import (
    Theme,
    ScalePolicy,
    CscanRule,
    GateType,
    GraphState,
    ZAxisUnit,
    AscanAmplitude
)
from ..shared import (
    INDICE_STACK_BSCAN,
    INDICE_STACK_SSCAN,
    INDICE_STACK_H_WIDTH,
    INDICE_STACK_V_WIDTH,
    INDICE_TAB_H_WIDTH_AMP,
    INDICE_TAB_H_WIDTH_MORPH,
    INDICE_TAB_V_WIDTH_AMP,
    INDICE_TAB_V_WIDTH_MORPH
)

from .graph_controller import GraphController
from .file_tree_controller import FileTreeController
from .plot_3d_controller import Plot3dController
from .context_manager import ContextManager, InvalidFileException
from .path_manager import PathManager


class MainController:
    DFT_LINHA = 0
    DFT_COLUNA = 0

    def __init__(self, view: JanelaAplicacao):

        self.view: JanelaAplicacao = view

        # Controllers Auxiliares
        self.path_manager: PathManager = PathManager()
        self.graph_controller: GraphController = GraphController(self)
        self.file_tree_controller: FileTreeController = FileTreeController(
            self)
        self.plot_3d_controller: Plot3dController = Plot3dController(self)

        if self.path_manager.contexto_existe():
            self.context_manager = ContextManager.from_pkl(
                self,
                self.path_manager.get_path_contexto()
            )

            # Caso encontre o contexto, mas ele seja incompatível
            if self.context_manager is None:
                self.context_manager = ContextManager(self)
                self.path_manager.get_path_contexto().unlink()

            else:
                self.graph_controller.update_graphs()
                self.file_tree_controller.atualizar_arvore_arquivos(
                    self.context_manager.contexts)

        else:
            self.context_manager = ContextManager(self)

        self.sincronizar_contexto()
        self.conectar_signals()

    def sincronizar_graph_state(self, estado) -> None:
        contexto_arquivo_atual = self.context_manager.get_current_context()

        if contexto_arquivo_atual is None:
            return None

        match(estado):
            case GraphState.INSPECTION:
                self.view.action_scan_amplitude.setChecked(True)
                self.view.stack_dir_sup.setCurrentIndex(INDICE_STACK_SSCAN)
                self.view.stack_esq_inf.setCurrentIndex(INDICE_STACK_BSCAN)
            case GraphState.WIDTH_AMP:
                self.view.action_scan_espessura.setChecked(True)
                self.view.stack_dir_sup.setCurrentIndex(INDICE_STACK_V_WIDTH)
                self.view.stack_esq_inf.setCurrentIndex(INDICE_STACK_H_WIDTH)
                self.view.tab_h_width.setCurrentIndex(INDICE_TAB_H_WIDTH_AMP)
                self.view.tab_v_width.setCurrentIndex(INDICE_TAB_V_WIDTH_AMP)
            case GraphState.WIDTH_MORPH:
                self.view.action_scan_espessura.setChecked(True)
                self.view.stack_dir_sup.setCurrentIndex(INDICE_STACK_V_WIDTH)
                self.view.stack_esq_inf.setCurrentIndex(INDICE_STACK_H_WIDTH)
                self.view.tab_h_width.setCurrentIndex(INDICE_TAB_H_WIDTH_MORPH)
                self.view.tab_v_width.setCurrentIndex(INDICE_TAB_V_WIDTH_MORPH)
            case GraphState.ROI:
                contexto_arquivo_atual.set_graph_state(GraphState.INSPECTION)
                self.view.action_scan_amplitude.setChecked(True)
            case _:
                raise ValueError("Estado Gráfico desconhecido")

        self.graph_controller.set_state(estado)

    def sincronizar_contexto_arquivo(self) -> None:
        contexto_arquivo_atual = self.context_manager.get_current_context()

        if contexto_arquivo_atual is None:
            return None

        regras_cscan = contexto_arquivo_atual.data.get_regras_cscan_validas()
        self.get_view().action_regra_a.setEnabled(CscanRule.A in regras_cscan)
        self.get_view().action_regra_b.setEnabled(CscanRule.B in regras_cscan)
        self.get_view().action_regra_i.setEnabled(CscanRule.I in regras_cscan)
        self.get_view().action_regra_a_menos_b.setEnabled(
            CscanRule.A_MINUS_B in regras_cscan
        )
        self.get_view().action_regra_espessura_a_menos_b.setEnabled(
            CscanRule.WIDTH_A_MENOS_B in regras_cscan
        )
        self.get_view().action_regra_espessura_a.setEnabled(
            CscanRule.WIDTH_A in regras_cscan
        )

        match(contexto_arquivo_atual.get_cscan_rule()):
            case CscanRule.A:
                self.view.action_regra_a.setChecked(True)
            case CscanRule.B:
                self.view.action_regra_b.setChecked(True)
            case CscanRule.I:
                self.view.action_regra_i.setChecked(True)
            case CscanRule.A_MINUS_B:
                self.view.action_regra_a.setChecked(True)
            case CscanRule.WIDTH_A_MENOS_B:
                self.view.action_regra_espessura_a_menos_b.setChecked(True)
            case CscanRule.WIDTH_A:
                self.view.action_regra_espessura_a.setChecked(True)
            case _:
                raise ValueError("Regra Cscan desconhecida")

        match(contexto_arquivo_atual.get_data().get_unidade_eixo_z()):
            case ZAxisUnit.TIME:
                self.view.action_eixo_z_tempo.setChecked(True)
            case ZAxisUnit.SPACE:
                self.view.action_eixo_z_espaco.setChecked(True)

        match(contexto_arquivo_atual.get_data().get_unidade_amplitude_ascan()):
            case AscanAmplitude.PERCENT:
                self.view.action_amplitude_percent.setChecked(True)
            case AscanAmplitude.DECIBEL:
                self.view.action_amplitude_decibel.setChecked(True)

        self.sincronizar_graph_state(contexto_arquivo_atual.get_graph_state())

        chaves_gates = contexto_arquivo_atual.data.gates.keys()
        self.get_view().action_gate_a.setChecked(
            GateType.GATE_A in chaves_gates
        )
        self.get_view().action_gate_b.setChecked(
            GateType.GATE_B in chaves_gates
        )
        self.get_view().action_gate_i.setChecked(
            GateType.GATE_I in chaves_gates
        )

        return None

    def sincronizar_contexto(self) -> None:
        self.config_tema(self.context_manager.get_theme())
        if self.context_manager.get_theme() == Theme.LIGHT:
            self.get_view().action_light.setChecked(True)
        elif self.context_manager.get_theme() == Theme.DARK:
            self.get_view().action_dark.setChecked(True)

        if self.context_manager.get_scale_policy() == ScalePolicy.FILL:
            self.get_view().action_fill_graph.setChecked(True)
        if self.context_manager.get_scale_policy() == ScalePolicy.REAL:
            self.get_view().action_real_scale.setChecked(True)

        self.get_view().action_transpose_ascans.setChecked(
            self.context_manager.is_ascan_transposed()
        )
        self.config_transporsicao_ascan(
            self.context_manager.is_ascan_transposed()
        )

        if (self.context_manager.is_ascan_transposed()):
            grafico = self.graph_controller.controller_ascan.grafico
            grafico.transpor_labels_eixos()

        self.sincronizar_contexto_arquivo()

        return None

    def save_context_manager(self, salvar_file_contexts: bool) -> None:
        if not salvar_file_contexts:
            self.context_manager.reset_file_contexts()

        self.context_manager.serialize(self.path_manager.get_pasta_local())
        return None

    def delete_context_manager(self) -> None:
        self.path_manager.delete_contexto()

        return None

    def get_view(self) -> JanelaAplicacao:
        return self.view

    def modificar_nome_janela(self, caminho_arquivo):
        nome_atual = self.view.windowTitle().split('-')[0].strip()
        self.view.setWindowTitle(nome_atual + f" - {caminho_arquivo}")
        return None

    def action_choose_and_open_file(self) -> None:
        caminho_arquivo = QFileDialog.getOpenFileName(
            self.view,
            "Choose Inspection File",
            str(Path.home()),
            "X3 NDE Files (*.nde *.pkl *.blk *.usd)"
        )[0]

        if caminho_arquivo == "":
            return None

        caminho_arquivo = Path(caminho_arquivo)

        self.open_file(caminho_arquivo)

    def open_file(self, caminho_arquivo: Path) -> None:
        try:
            self.context_manager.load_file(caminho_arquivo)
        except InvalidFileException as e:
            print("Capturou uma excessão")
            self.trigger_warning_message(str(e), "Corrupted File Exception")
        except NotImplementedError as e:
            print("Capturou uma excessão")
            self.trigger_warning_message(str(e), "Corrupted File Exception")

        self.sincronizar_contexto_arquivo()
        self.update_interface()

        return None

    def action_choose_and_open_directory(self) -> None:
        caminho_pasta = QFileDialog.getExistingDirectory(
            self.view,
            "Choose Inspection Directory",
            str(Path.home()),
            QFileDialog.ShowDirsOnly
        )[0]

        if caminho_pasta == "":
            return None

        print(caminho_pasta)

        caminho_pasta = Path(caminho_pasta)
        print("Pasta Selecionada:", caminho_pasta)

        for caminho_arquivo in caminho_pasta.iterdir():
            print("Abrindo", caminho_arquivo.name)
            self.open_file(caminho_arquivo)

        return None

    def update_interface(self) -> None:
        current_context = self.context_manager.get_current_context()
        print(current_context)
        caminho_arquivo = current_context.get_file_path()
        self.modificar_nome_janela(caminho_arquivo)
        self.graph_controller.reset_roi_ascan()
        self.graph_controller.update_graphs()
        self.file_tree_controller.atualizar_arvore_arquivos(
            self.context_manager.contexts
        )

    def trigger_warning_message(
        self,
        warning_text: str,
        title="System Warning"
    ) -> None:

        QMessageBox.warning(
            self.view,
            title,
            warning_text,
            QMessageBox.Ok,
        )

        return None

    def trigger_info_message(self, info_text, title="System Info") -> None:
        QMessageBox.warning(
            self.view,
            title,
            info_text,
            QMessageBox.Ok,
        )

        return None

    def action_save_usd_file(self) -> None:
        contexto_atual = self.context_manager.get_current_context()

        if contexto_atual is None:
            self.trigger_warning_message(
                "Can't export file when no files are open",
                title="No Files Warning"
            )

            return None

        nome_arquivo_atual = contexto_atual.get_file_path().name
        nome_arquivo_atual = ".".join(nome_arquivo_atual.split(".")[:-1])

        caminho_arquivo = QFileDialog.getSaveFileName(
            self.view,
            "Insert usd File Name",
            str(Path.home() / "Downloads" / nome_arquivo_atual),
            "US Data File (*.usd)"
        )[0]

        self.context_manager.get_current_context().save_as_usd(
            Path(caminho_arquivo)
        )

        self.trigger_info_message(
            f"File Saved Successfully at:\n{caminho_arquivo}")

        return None

    def action_save_npz_file(self) -> None:
        contexto_atual = self.context_manager.get_current_context()

        if contexto_atual is None:
            self.trigger_warning_message(
                "Can't export file when no files are open",
                title="No Files Warning"
            )

            return None

        nome_arquivo_atual = contexto_atual.get_file_path().name
        nome_arquivo_atual = ".".join(nome_arquivo_atual.split(".")[:-1])

        caminho_arquivo = QFileDialog.getSaveFileName(
            self.view,
            "Insert npz File Name",
            str(Path.home() / "Downloads" / nome_arquivo_atual),
            "Numpy Zip File (*.npz)"
        )[0]

        self.context_manager.get_current_context().save_as_npz(
            Path(caminho_arquivo)
        )

        self.trigger_info_message(
            f"File Saved Successfully at:\n{caminho_arquivo}")

        return None

    def action_save_csv_file(self) -> None:
        contexto_atual = self.context_manager.get_current_context()

        if contexto_atual is None:
            self.trigger_warning_message(
                "Can't export file when no files are open",
                title="No Files Warning"
            )

            return None

        nome_arquivo_atual = contexto_atual.get_file_path().name
        nome_arquivo_atual = ".".join(nome_arquivo_atual.split(".")[:-1])

        caminho_arquivo = QFileDialog.getSaveFileName(
            self.view,
            "Insert csv File Name",
            str(Path.home() / "Downloads" / nome_arquivo_atual),
            "CSV File (*.csv)"
        )[0]

        self.context_manager.get_current_context().save_as_csv(
            Path(caminho_arquivo)
        )

        self.trigger_info_message(
            f"File Saved Successfully at:\n{caminho_arquivo}")

        return None

    def rotina_encerramento_janela(self, event):
        if len(self.context_manager.contexts) == 0:
            self.save_context_manager(salvar_file_contexts=True)
            event.accept()
            return None

        resposta = QMessageBox.question(
            self.view,
            "Quit",
            "Save inspection state before leaving?",
            QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel
        )

        if resposta == QMessageBox.Yes:
            self.save_context_manager(salvar_file_contexts=True)
            event.accept()
        elif resposta == QMessageBox.No:
            self.save_context_manager(salvar_file_contexts=False)
            event.accept()
        else:
            event.ignore()

    def config_unidade_eixo_z(self, unidade: ZAxisUnit) -> None:
        contexto_atual = self.context_manager.get_current_context()

        if contexto_atual is None:
            self.trigger_warning_message(
                "Can Only change Z-Axis Unit when file is loaded.",
                title="No Files Warning"
            )
            return None

        self.graph_controller.controller_ascan.reset_estado_gates()
        contexto_atual.get_data().set_unidade_eixo_z(unidade)
        self.graph_controller.update_graphs()
        return None

    def config_amplitude_ascan(
        self,
        unidade_amplitude: AscanAmplitude
    ) -> None:

        contexto_atual = self.context_manager.get_current_context()

        if (contexto_atual is None):
            return None

        contexto_atual.get_data().set_unidade_amplitude_ascan(
            unidade_amplitude
        )

        self.graph_controller.update_graphs()
        return None

    def config_tema(self, tema: Theme) -> None:
        # De fato muda o tema da aplicação
        self.graph_controller.set_tema(tema)

        # Armazena o tema da aplicação como default do app
        self.context_manager.set_tema(tema)

        self.graph_controller.update_graphs()
        return None

    def config_escala(self, escala: ScalePolicy) -> None:
        self.context_manager.set_scale_policy(escala)
        self.graph_controller.update_graphs()

    def config_transporsicao_ascan(self, status: bool) -> None:
        self.context_manager.set_ascan_transposed(status)
        self.graph_controller.transpose_ascan(status)

    def config_regra_cscan(self, regra_cscan: CscanRule) -> None:
        self.context_manager.get_current_context().set_cscan_rule(regra_cscan)
        self.graph_controller.ajustar_regra_cscan(regra_cscan)
        self.graph_controller.update_graphs()

    def toggle_gate(
        self,
        objeto: QAction,
        tipo_gate: GateType,
        status: bool
    ) -> None:

        contexto_atual = self.context_manager.get_current_context()

        if contexto_atual is None:
            return None

        if status:
            contexto_atual.get_data().create_gate(tipo_gate)

        else:
            regra_atual = contexto_atual.get_cscan_rule()
            requisitos = contexto_atual.data.get_requisitos_regra_cscan(
                regra_atual
            )

            if tipo_gate in requisitos:
                self.trigger_warning_message(
                    "This gate is being used by the current C-Scan Threshold" +
                    " configuration.\nSelect a different Threshold before" +
                    " removing this gate.",
                    "Gate Removal Error"
                )

                objeto.setChecked(True)

                return None

            contexto_atual.get_data().destroy_gate(tipo_gate)

        self.sincronizar_contexto_arquivo()
        self.graph_controller.update_graphs()

        return None

    def save_splitter_states(self) -> None:
        contexto_atual = self.context_manager.get_current_context()

        if contexto_atual is None:
            return None

        estados = [
            self.get_view().splitter.saveState(),
            self.get_view().splitter_2.saveState(),
            self.get_view().splitter_3.saveState(),
        ]

        contexto_atual.set_splitter_states(*estados)

        return None

    def acao_tab(self, tab) -> None:
        indice = tab.currentIndex()

        indices_morfologia = [
            INDICE_TAB_H_WIDTH_MORPH,
            INDICE_TAB_V_WIDTH_MORPH
        ]

        indices_amplitude = [
            INDICE_TAB_H_WIDTH_AMP,
            INDICE_TAB_V_WIDTH_AMP
        ]

        if indice in indices_morfologia:
            self.set_graph_state(GraphState.WIDTH_MORPH)
        elif indice in indices_amplitudes:
            self.set_graph_state(GraphState.WIDTH_AMP)

        self.view.tab_h_width.setCurrentIndex(indice)
        self.view.tab_v_width.setCurrentIndex(indice)

        return None

    def acao_stack_esq_inf(self) -> None:
        indice = self.view.stack_esq_inf.currentIndex()

        if indice == INDICE_STACK_BSCAN:
            self.set_graph_state(GraphState.INSPECTION)

        elif indice == INDICE_STACK_H_WIDTH or indice == INDICE_STACK_V_WIDTH:
            self.acao_tab(self.view.tab_h_width)

        return None

    def acao_stack_dir_sup(self) -> None:
        indice = self.view.stack_dir_sup.currentIndex()

        if indice == INDICE_STACK_SSCAN:
            self.set_graph_state(GraphState.INSPECTION)

        elif indice == INDICE_STACK_H_WIDTH or indice == INDICE_STACK_V_WIDTH:
            self.acao_tab(self.view.tab_v_width)

        return None

    def set_graph_state(self, estado: GraphState) -> None:
        contexto = self.context_manager.get_current_context()

        if contexto is None:
            self.trigger_warning_message(
                "Can't change graph state when no Files are open.",
                title="No Files Warning"
            )
            return None

        if estado not in contexto.data.get_graph_states_validos():
            mensagem = f"The {estado.name} isn't valid with the current" +\
                " active gates.\nThe following Gates are necessary:"

            for gate in contexto.data.get_requisitos_graph_state(estado):
                mensagem += f"\n\t- {gate.name}"

            self.trigger_info_message(
                mensagem, title="Unavailable Graph State")

            # Restaura o contexto com estado anterior
            self.sincronizar_contexto_arquivo()
            return None

        self.sincronizar_graph_state(estado)
        self.graph_controller.update_graphs()
        return None

    def conectar_signals(self):
        self.view.action_open_file.triggered.connect(
            self.action_choose_and_open_file
        )
        self.view.action_open_directory.triggered.connect(
            self.action_choose_and_open_directory
        )
        self.view.action_save_usd.triggered.connect(self.action_save_usd_file)
        self.view.action_save_npz.triggered.connect(self.action_save_npz_file)
        self.view.action_save_csv.triggered.connect(self.action_save_csv_file)

        self.view.action_light.triggered.connect(
            lambda: self.config_tema(Theme.LIGHT))
        self.view.action_dark.triggered.connect(
            lambda: self.config_tema(Theme.DARK))

        self.view.action_transpose_ascans.triggered.connect(
            lambda x: self.config_transporsicao_ascan(x)
        )

        self.view.action_eixo_z_tempo.triggered.connect(
            lambda: self.config_unidade_eixo_z(ZAxisUnit.TIME)
        )
        self.view.action_eixo_z_espaco.triggered.connect(
            lambda: self.config_unidade_eixo_z(ZAxisUnit.SPACE)
        )

        self.view.action_fill_graph.triggered.connect(
            lambda: self.config_escala(ScalePolicy.FILL)
        )
        self.view.action_real_scale.triggered.connect(
            lambda: self.config_escala(ScalePolicy.REAL)
        )

        self.view.action_regra_a.triggered.connect(
            lambda: self.config_regra_cscan(CscanRule.A)
        )
        self.view.action_regra_b.triggered.connect(
            lambda: self.config_regra_cscan(CscanRule.B)
        )
        self.view.action_regra_i.triggered.connect(
            lambda: self.config_regra_cscan(CscanRule.I)
        )
        self.view.action_regra_a_menos_b.triggered.connect(
            lambda: self.config_regra_cscan(CscanRule.A_MINUS_B)
        )
        self.view.action_regra_espessura_a_menos_b.triggered.connect(
            lambda: self.config_regra_cscan(CscanRule.WIDTH_A_MENOS_B)
        )
        self.view.action_regra_espessura_a.triggered.connect(
            lambda: self.config_regra_cscan(CscanRule.WIDTH_A)
        )

        self.view.action_amplitude_percent.triggered.connect(
            lambda: self.config_amplitude_ascan(AscanAmplitude.PERCENT)
        )

        self.view.action_amplitude_decibel.triggered.connect(
            lambda: self.config_amplitude_ascan(AscanAmplitude.DECIBEL)
        )

        self.view.action_gate_a.triggered.connect(
            lambda booleano: self.toggle_gate(
                self.view.action_gate_a, GateType.GATE_A, booleano
            )
        )
        self.view.action_gate_b.triggered.connect(
            lambda booleano: self.toggle_gate(
                self.view.action_gate_b, GateType.GATE_B, booleano
            )
        )
        self.view.action_gate_i.triggered.connect(
            lambda booleano: self.toggle_gate(
                self.view.action_gate_i, GateType.GATE_I, booleano
            )
        )
        self.view.action_scan_amplitude.triggered.connect(
            lambda: self.set_graph_state(GraphState.INSPECTION)
        )
        self.view.action_scan_espessura.triggered.connect(
            lambda: self.set_graph_state(GraphState.WIDTH_AMP)
        )
        self.view.stack_esq_inf.currentChanged.connect(
            lambda: self.acao_stack_esq_inf()
        )
        self.view.stack_dir_sup.currentChanged.connect(
            lambda: self.acao_stack_dir_sup()
        )
        self.view.tab_h_width.currentChanged.connect(
            lambda: self.acao_tab(self.view.tab_h_width)
        )
        self.view.tab_v_width.currentChanged.connect(
            lambda: self.acao_tab(self.view.tab_v_width)
        )

        self.view.fechando_janela.connect(
            lambda x: self.rotina_encerramento_janela(x)
        )

        self.view.action_gate.triggered.connect(lambda: self.debug_func())

    def remover_contexto(self, idx: int) -> None:
        self.context_manager.delete_file(self.context_manager.contexts[idx])

        if len(self.context_manager.contexts) >= 1:
            self.trocar_contexto((idx - 1) %
                                 len(self.context_manager.contexts))

        else:
            self.context_manager.reset_file_contexts()
            self.graph_controller.ativar_interatividade(False)
            self.graph_controller.clear_graphs()

        return None

    def trocar_contexto(self, idx: int) -> None:
        self.context_manager.set_context_idx(idx)
        self.sincronizar_contexto_arquivo()
        self.graph_controller.reset_roi_ascan()
        self.graph_controller.update_graphs()

    def debug_func(self) -> None:
        from ..model import GateType
        contexto = self.context_manager.get_current_context()
        if contexto is None:
            return None

        self.graph_controller.update_graphs()
        self.graph_controller.controller_cscan.grafico.color_bar.show()
        print(contexto.get_data().gates)
        print(contexto.get_data().get_gate_plot(GateType.GATE_A))
        return None
