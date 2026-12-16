from pathlib import Path
import traceback
from typing import Union, List, TYPE_CHECKING, Optional
import pickle

if TYPE_CHECKING:
    from .main_presenter import MainController

from ..model import (
    UsData,
    UsDataFromUsData,
)

from ..shared import (
    ScalePolicy,
    Theme,
    DisplayState,
    AxisType,
    GraphState,
    CscanRule,
    DFT_CSCAN_RULE,
    DFT_CONTEXT_NAME,
    DFT_GRAPH_STATE,
    FACTORY_DICT
)

class InvalidFileException(Exception):
    def __init__(self, msg: str):
        super().__init__(msg)


class FileContext:
    DFT_LINHA = 0
    DFT_COLUNA = 0
    DFT_GATE_IDX = 0
    DFT_NOME = "Inspection"
    DFT_REGRA_CSCAN = DFT_CSCAN_RULE
    DFT_GRAPH_STATE = DFT_GRAPH_STATE

    def __init__(self, data: UsData, file_path: Path, nome: str = ""):
        self.file_path = file_path if isinstance(
            file_path, Path) else Path(file_path)
        self.row = self.DFT_LINHA
        self.col = self.DFT_COLUNA
        self.gate_idx = self.DFT_GATE_IDX
        self.data = data
        self.name = nome or self.DFT_NOME
        self.cscan_rule = self.DFT_REGRA_CSCAN
        self.graph_state = self.DFT_GRAPH_STATE

    def set_file_path(self, file_path: Path) -> None:
        if not file_path.exists():
            raise FileNotFoundError("Invalid File Path")

        self.file_path = file_path

    def set_name(self, name: str) -> None:
        self.name = name
        return None

    def get_name(self) -> str:
        return self.name

    def get_cscan_rule(self) -> CscanRule:
        return self.cscan_rule

    def set_cscan_rule(self, rule: CscanRule) -> None:
        if rule not in CscanRule:
            raise ValueError("Invalid Cscan Rule")

        self.cscan_rule = rule
        return None

    def set_row(self, row: int) -> None:
        if row < 0 or row > self.data.axis[AxisType.Y].qtd_pontos:
            raise ValueError("Row index out of range")

        self.row = row

    def get_row(self) -> int:
        return self.row

    def set_col(self, col: int) -> None:
        if col < 0 or col > self.data.axis[AxisType.X].qtd_pontos:
            raise ValueError(
                "Column index out of range")

        self.col = col

    def get_col(self) -> int:
        return self.col

    def get_file_path(self) -> Path:
        return self.file_path

    def get_gate_idx(self) -> int:
        return self.gate_idx

    def set_gate_idx(self, gate_idx: int):
        if gate_idx < 0 or gate_idx >= len(self.data.gates):
            raise IndexError(
                "Gate Index out of range")

        self.gate_idx = gate_idx

        return None

    def get_data(self) -> UsData:
        return self.data

    def set_graph_state(self, state: GraphState) -> None:
        if state not in GraphState:
            raise ValueError(
                "Unknown Graph State"
            )

        self.graph_state = state
        return None

    def get_graph_state(self) -> GraphState:
        return self.graph_state

    def save_as_usd(self, file_path: Path) -> None:
        with open(file_path, "wb") as fp:
            pickle.dump(self, fp)
        return None

    def save_as_npz(self, file_path: Path) -> None:
        self.data.to_npz(file_path)
        return None

    def save_as_csv(self, file_path: Path) -> None:
        self.data.to_csv(file_path)
        return None


class ContextManager:
    __slots__ = [
        "contexts", "context_idx", "main_controller",
        "theme", "scale_policy", "display_state", "ascan_transposed",
    ]

    DFT_CONTEXT_IDX = -1
    DFT_THEME = Theme.LIGHT
    DFT_SCALE_POLICY = ScalePolicy.FILL
    DFT_DISPLAY_STATE = DisplayState.ALL
    DFT_ASCAN_TRANSPOSED = False

    def __init__(self, parent_controller: "MainController"):
        self.main_controller = parent_controller
        self.contexts: List[FileContext] = []
        self.context_idx = self.DFT_CONTEXT_IDX
        self.theme = self.DFT_THEME
        self.scale_policy = self.DFT_SCALE_POLICY
        self.display_state = self.DFT_DISPLAY_STATE
        self.ascan_transposed = self.DFT_ASCAN_TRANSPOSED

    def is_ascan_transposed(self) -> bool:
        return self.ascan_transposed

    def set_ascan_transposed(self, status: bool) -> None:
        self.ascan_transposed = status

        return None

    def get_theme(self) -> None:
        return self.theme

    def set_tema(self, tema: Theme) -> None:
        if tema not in Theme:
            raise ValueError("Invalid Theme")

        self.theme = tema
        return None

    def get_scale_policy(self) -> ScalePolicy:
        return self.scale_policy

    def set_scale_policy(self, scale: ScalePolicy) -> None:
        if scale not in ScalePolicy:
            raise ValueError("Invalid Scale")

        self.scale_policy = scale
        return None

    def load_new_context_from_roi(
            self,
            file_context: FileContext,
            z_i: float,
            z_f: float
    ) -> None:
        us_data_from_roi = UsDataFromUsData.create(file_context.data, z_i, z_f)

        self.contexts.append(
            FileContext(
                us_data_from_roi,
                file_context.file_path,
                nome=file_context.name + "_cut"
            )
        )

        self.context_idx = len(self.contexts) - 1

        return None

    def load_folder(self, dir_path: Union[Path, str]) -> None:
        if not isinstance(dir_path, Path):
            dir_path = Path(dir_path)

        if not dir_path.is_dir():
            raise ValueError("Caminho de diretorio inválido")

        for file in dir_path.iterdir():
            self.load_file(file)

        return None

    def load_file(self, file_path: Union[Path, str]) -> None:
        file_path = file_path if isinstance(
            file_path, Path) else Path(file_path)

        extension = "." + file_path.name.casefold().split('.')[-1]

        if extension not in FACTORY_DICT.keys():
            raise NotImplementedError(f"FileType {extension} is not yet supported.")

        try:
            us_data_list = FACTORY_DICT[extension].create(file_path)
        except Exception as e:
            print(f"{type(e).__name__}: {e}")
            raise InvalidFileException(f"Corrupted File of {extension} Format")        

        if isinstance(us_data_list, FileContext):
            self.contexts.append(us_data_list)

        else:
            for us_data in us_data_list:
                self.contexts.append(FileContext(us_data, file_path))

        self.context_idx = len(self.contexts) - 1

    def delete_file(self, context: FileContext) -> None:
        if context not in self.contexts:
            return None

        self.contexts.remove(context)
        self.main_controller.file_tree_controller.atualizar_arvore_arquivos(
            self.contexts)
        return None

    def set_context_idx(self, idx: int) -> None:

        if idx < 0 or idx >= len(self.contexts):
            raise IndexError(f"Contexto inválido: {idx}")

        self.context_idx = idx

        return None

    def get_context_idx(self) -> None:
        return self.context_idx

    def get_context_by_id(self, idx: int) -> FileContext:
        if idx >= len(self.contexts):
            raise IndexError("Erro ao recuperar contexto por id inválido.")

        return self.contexts[idx]

    def get_current_context(self) -> Optional[FileContext]:
        if self.context_idx == -1:
            return None

        return self.contexts[self.context_idx]

    def is_file_loaded(self) -> bool:
        return len(self.contexts) != 0

    def reset_file_contexts(self) -> None:
        self.contexts = []
        self.context_idx = self.DFT_CONTEXT_IDX
        return None

    def serialize(self, pasta: Path, file_name=DFT_CONTEXT_NAME):
        print("Salvando arquivo contexto em", pasta)
        main_controller = self.main_controller

        if not pasta.exists():
            raise FileNotFoundError(
                "Caminho para serialização do contexto não existe")

        with open(pasta / file_name, "wb") as fp:
            self.main_controller = None
            pickle.dump(self, fp)

        self.main_controller = main_controller

        return None

    @ classmethod
    def from_pkl(
            cls,
            parent: "MainController",
            path_arquivo_contexto: Path
    ) -> Optional["ContextManager"]:

        context_manager = None
        print(path_arquivo_contexto)

        if not path_arquivo_contexto.exists():
            raise FileNotFoundError(
                f"Arquivo de contexto {path_arquivo_contexto.name} não" +
                f" existe em {path_arquivo_contexto}"
            )

        if not path_arquivo_contexto.name.endswith(".ust"):
            raise PermissionError(
                "Arquivo selecionado não possui a extensão correta." +
                "\nSelecione um arquivo \".ust\""
            )

        try:
            with open(path_arquivo_contexto, "rb") as fp:
                print("Tentando leitura context manager")
                context_manager = pickle.load(fp)
                context_manager.main_controller = parent

        except (
            AttributeError,
            EOFError,
            ImportError,
            IndexError,
            pickle.UnpicklingError
        ):
            print("Erro encontrado ao ler arquivo de contexto")

        except Exception as e:
            print("Excessão inesperada: ", traceback.format_exc(e))
            print("Trate essa exceção no arquivo main_controller.py")

        if not isinstance(context_manager, ContextManager):
            print("Arquivo pickle não é um ContextManager")
            return None

        return context_manager
