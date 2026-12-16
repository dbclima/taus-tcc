"""
Módulo `plot_3d_controller.py` que administra o plot de dados em 3D da interface com base no UsData instanciado.

Classes
---------
- Plot3dController
    - Classe encarregada de implementar as funcionalidades de visualização em 3d da interface principal.
    
Notes
-----
Este módulo utiliza a biblioteca pyvista, externa ao PyQt5 (utilizada em todo o resto da aplicação).
Sujeito a atualizações para que se adeque visualmente ao restante da interface.
"""

# Bibliotecas Padrão
from typing import TYPE_CHECKING

# Bibliotecas Instaladas
import numpy as np
import pyvista as pv

pv.global_theme.font.size = 20

if TYPE_CHECKING:
    from .main_presenter import MainController


class Plot3dController:
    """Classe que implementa as funcionalidades de visualização em 3d da interface principal."""
    NOME_ESCALA_COR = "Amplitude"

    def __init__(self, controller_pai: "MainController"):
        self.controller_pai = controller_pai

        self._conectar_signals()

    def plot_3d(self) -> None:
        """
        Cria o plot e a janela de visualização.

        Usa a amplitude do UsData para remontar um paralelepípedo simples. Não preserva as proporções
        da peça original (sujeito à mudanças).

        Returns
        -------
        - None

        Examples
        --------
        >>> plot_3d_controller = Plot3dController(main_controller)
        >>> plot_3d_controller.plot_3d()
        None
        """
        data = self.controller_pai.context_manager.get_current_context().data.amplitude

        cmin = self.controller_pai.get_view().spin_min_color_bar.value()
        cmax = self.controller_pai.get_view().spin_max_color_bar.value()

        data = np.clip(data, a_min=cmin, a_max=cmax)

        # Criando a grid
        self.grid = pv.ImageData()
        self.grid.dimensions = np.array(data.shape) + 1
        self.grid.spacing = (1, 1, 1)
        self.grid.origin = (0, 0, 0)
        self.grid.cell_data[self.NOME_ESCALA_COR] = data.flatten(order="F")

        # Plot
        self.plotter = pv.Plotter()
        self.actor = self.plotter.add_mesh(self.grid, scalars=self.NOME_ESCALA_COR, clim=(cmin, cmax))
        self.plotter.add_slider_widget(
            callback=self._update_threshold,
            rng=[cmin, cmax],
            value=(cmin + cmax) // 2,
            title=self.NOME_ESCALA_COR,
            pointa=(0.1, 0.2),
            pointb=(0.9, 0.2),
            style="modern",
            title_height=0.04
        )
        # self.plotter.add_mesh_threshold(
        #     self.grid,
        #     scalars=self.NOME_ESCALA_COR,
        #     clim=(cmin, cmax),   # fixa escala de cor
        #     invert=False,    # se True inverte a seleção
        #     pointa=(0.1, 0.2),
        #     pointb=(0.9, 0.2),
        # )
        self.plotter.add_title(self.controller_pai.context_manager.get_current_context().get_file_path().name, font="arial", font_size=20)
        self.plotter.show()

    def _conectar_signals(self) -> None:
        """
        Conecta os signals da view com as funcionalidades definidas pela classe.

        Returns
        -------
        - None
        """
        self.controller_pai.get_view().action_3d.triggered.connect(lambda: self.plot_3d())
        return None
    
    def _update_threshold(self, valor):
        """
        Atualiza o threshold (cmin e cmax) do plot 3d.

        Atualiza o threshold com base no estado atual da interface, consultando os valores de mínimo e máximo
        do colorbar

        Returns
        -------
        - None
        """
        modificado = self.grid.threshold(valor, scalars=self.NOME_ESCALA_COR)
        self.plotter.remove_actor(self.actor)

        cmin = self.controller_pai.get_view().spin_min_color_bar.value()
        cmax = self.controller_pai.get_view().spin_max_color_bar.value()

        self.actor = self.plotter.add_mesh(modificado, scalars=self.NOME_ESCALA_COR, clim=(cmin, cmax))

