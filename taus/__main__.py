import sys
from PyQt5.QtWidgets import QApplication

from .src.view import JanelaAplicacao
from .src.controller import MainController


if __name__ == "__main__":
    app = QApplication(sys.argv)

    view = JanelaAplicacao()
    controller = MainController(view)

    view.showMaximized()
    sys.exit(app.exec_())
