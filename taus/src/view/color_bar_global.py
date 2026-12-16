from typing import List, Protocol, Tuple
from PyQt5.QtWidgets import QLayout, QSpinBox
import pyqtgraph as pg

from . import CustomGraph
from ..shared import DFT_CMAP_RANGE


class Subscriber(Protocol):

    def set_levels(cmin: float, cmax: float):
        ...


class ColorBarGlobal:
    __slots__ = [
        "subscribers",
        "parent_layout",
        "spin_min",
        "spin_max",
        "cbar"
    ]

    def __init__(
            self,
            layout: QLayout,
            spin_min: QSpinBox,
            spin_max: QSpinBox
    ):
        self.subscribers: List = list()

        self.spin_min = spin_min
        self.spin_max = spin_max
        self.parent_layout = layout

        self.criar_color_bar()

        self.cbar.color_bar.sigLevelsChanged.connect(
            lambda _: self.notify(self.get_limites())
        )

    def ativar(self, status: bool) -> None:
        self.cbar.setInteractive(status)
        return None

    def criar_color_bar(self) -> None:
        imagem_temporaria = pg.ImageItem()

        self.cbar: CustomGraph = CustomGraph("")
        self.cbar.addItem(imagem_temporaria)
        self.cbar.getPlotItem().hideAxis('bottom')
        self.cbar.getPlotItem().hideAxis('top')
        self.cbar.getPlotItem().hideAxis('left')
        self.cbar.getPlotItem().hideAxis('right')
        self.cbar.getPlotItem().getViewBox().setDefaultPadding(0)
        self.cbar.getPlotItem().getViewBox().setMouseEnabled(False, False)
        self.cbar.color_bar.show()

        self.cbar.color_bar.setColorMap(pg.colormap.get("viridis"))
        self.cbar.color_bar.setImageItem(imagem_temporaria)
        self.cbar.color_bar.setLevels(DFT_CMAP_RANGE)

        self.parent_layout.addWidget(self.cbar)
        return None

    def get_limites(self) -> Tuple[float, float]:
        return self.cbar.color_bar.levels()

    def set_limites(self, minimo: float, maximo: float) -> None:
        self.cbar.color_bar.setLevels((minimo, maximo))
        self.notify((minimo, maximo))

    def subscribe(self, obj: Subscriber) -> None:
        if not hasattr(obj, "set_levels"):
            raise ValueError(
                "Inscrito inválido. " +
                f"Implementar métodos necessários em {type(obj)}"
            )

        if obj in self.subscribers:
            print("Objeto já está inscrito na ColorBarGlobal")
            return None

        self.subscribers.append(obj)

    def unsubscribe(self, obj: Subscriber) -> None:
        if obj not in self.subscribers:
            print("Objeto não está inscrito na ColorBarGlobal")
            return None

        self.subscribers.remove(obj)

    def notify(self, limites: Tuple[float, float]):
        minimo, maximo = limites

        # Atualizando os inscritos
        for sub in self.subscribers:
            sub.set_levels(minimo, maximo)

        # Atualizando os spins do pai
        self.spin_min.blockSignals(True)
        self.spin_min.setValue(int(minimo))
        self.spin_min.blockSignals(False)

        self.spin_max.blockSignals(True)
        self.spin_max.setValue(int(maximo))
        self.spin_max.blockSignals(False)
