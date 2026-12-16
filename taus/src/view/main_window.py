import qdarktheme
import pyqtgraph as pg
from PyQt5.QtWidgets import QMainWindow, QActionGroup
from PyQt5.QtGui import QKeySequence
from PyQt5.QtCore import pyqtSignal, QEvent

from .graph import CustomGraph

# Importando arquivo de layout gerado pelo pyuic.exe
from ...assets.layout.ust_main_window import Ui_MainWindow

qdarktheme.enable_hi_dpi()


class JanelaAplicacao(QMainWindow, Ui_MainWindow):
    __slots__ = [
        "ascan",
        "bscan",
        "cscan",
        "sscan",
        "v_width",
        "h_width",
        "v_width_morph",
        "h_width_morph"
    ]

    fechando_janela = pyqtSignal(QEvent)

    DEFAULT_ACTION_GROUPS = 0
    NOME_JANELA = "UST"

    SHORT_CUTS = {
        "abrir arquivo": QKeySequence("Ctrl+O"),
        "abrir diretorio": QKeySequence("Ctrl+D"),
        "transpose ascan": QKeySequence("Ctrl+T"),
        "save as usd": QKeySequence("Ctrl+S"),
        "roi": QKeySequence("Ctrl+R"),
        "gate a": QKeySequence("Ctrl+A"),
        "gate b": QKeySequence("Ctrl+B"),
        "gate i": QKeySequence("Ctrl+I")
    }

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setWindowTitle(self.NOME_JANELA)
        qdarktheme.setup_theme('light')

        self.configurar_shortcuts()
        self.configurar_graficos()

        # Acoes do menu que sao mutuamente exclusivas
        self.radio_actions = [
            [self.action_light, self.action_dark],
            [self.action_fill_graph, self.action_real_scale],
            [
                self.action_regra_a,
                self.action_regra_b,
                self.action_regra_i,
                self.action_regra_a_menos_b,
                self.action_regra_espessura_a_menos_b,
                self.action_regra_espessura_a
            ],
            [self.action_scan_amplitude, self.action_scan_espessura],
            [self.action_eixo_z_espaco, self.action_eixo_z_tempo],
            [self.action_amplitude_percent, self.action_amplitude_decibel]
        ]

        self.configurar_radio_actions()

    def configurar_shortcuts(self):
        self.action_open_file.setShortcut(self.SHORT_CUTS["abrir arquivo"])
        self.action_open_directory.setShortcut(
            self.SHORT_CUTS["abrir diretorio"]
        )
        self.action_transpose_ascans.setShortcut(
            self.SHORT_CUTS["transpose ascan"]
        )
        self.action_save_usd.setShortcut(self.SHORT_CUTS["save as usd"])
        self.action_roi.setShortcut(self.SHORT_CUTS["roi"])
        self.action_gate_a.setShortcut(self.SHORT_CUTS["gate a"])
        self.action_gate_b.setShortcut(self.SHORT_CUTS["gate b"])
        self.action_gate_i.setShortcut(self.SHORT_CUTS["gate i"])

    def configurar_radio_actions(self):
        self.radio_action_groups = list()

        for idx, actions in enumerate(self.radio_actions):
            self.radio_action_groups.append(QActionGroup(self))
            actions[self.DEFAULT_ACTION_GROUPS].trigger()

            for action in actions:
                self.radio_action_groups[idx].addAction(action)

            self.radio_action_groups[idx].setExclusive(True)

    def configurar_graficos(self) -> None:
        self.ascan = CustomGraph(
            "A-Scan", x_label="[mm]", y_label="Amplitude [%]"
        )
        self.layout_ascan.addWidget(self.ascan)

        self.bscan = CustomGraph("B-Scan", x_label="[mm]", y_label="[mm]")
        self.layout_bscan.addWidget(self.bscan)

        self.cscan = CustomGraph("C-Scan", x_label="[mm]", y_label="[mm]")
        self.layout_cscan.addWidget(self.cscan)

        self.sscan = CustomGraph("D-Scan", x_label="[mm]", y_label="[mm]")
        self.layout_sscan.addWidget(self.sscan)

        self.v_width = CustomGraph("Vertical Width", inverter_y=False)
        self.layout_v_width_amp.addWidget(self.v_width)

        self.v_width_morph = CustomGraph("Vertical Width (Morphology)")
        self.layout_v_width_morph.addWidget(self.v_width_morph)

        self.h_width = CustomGraph("Horizontal Width", inverter_y=False)
        self.layout_h_width_amp.addWidget(self.h_width)

        self.h_width_morph = CustomGraph("Horizontal Width (Morphology)")
        self.layout_h_width_morph.addWidget(self.h_width_morph)

    def get_ascan(self) -> CustomGraph:
        return self.ascan

    def get_bscan(self) -> CustomGraph:
        return self.bscan

    def get_cscan(self) -> CustomGraph:
        return self.cscan

    def get_sscan(self) -> CustomGraph:
        return self.sscan

    def get_h_width(self) -> CustomGraph:
        return self.h_width

    def get_h_width_morph(self) -> CustomGraph:
        return self.h_width_morph

    def get_v_width(self) -> CustomGraph:
        return self.v_width

    def get_v_width_morph(self) -> CustomGraph:
        return self.v_width_morph

    def closeEvent(self, event):
        self.fechando_janela.emit(event)
