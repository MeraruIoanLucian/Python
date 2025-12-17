from typing import List, Tuple, Optional
from dataclasses import dataclass
from .parser import ParsedFunction
from .utils import Colors, format_table, save_table_csv, save_to_file


@dataclass
class TruthTable:
    num_variables: int
    variable_names: List[str]
    rows: List[Tuple[Tuple[int, ...], Optional[int]]]

    @property
    def num_rows(self) -> int:
        return len(self.rows)


def generate_truth_table(func: ParsedFunction, variable_names: Optional[List[str]] = None) -> TruthTable:
    n = func.num_variables
    if variable_names is None:
        variable_names = list("ABCD"[:n])

    rows = []
    for i in range(2 ** n):
        inputs = tuple((i >> (n - 1 - j)) & 1 for j in range(n))
        if i in func.minterms:
            output = 1
        elif i in func.dont_cares:
            output = None
        else:
            output = 0
        rows.append((inputs, output))

    return TruthTable(num_variables=n, variable_names=variable_names, rows=rows)


def format_truth_table(table: TruthTable, colors: Optional[Colors] = None) -> str:
    headers = table.variable_names + ["F"]
    formatted_rows = []

    for inputs, output in table.rows:
        row = [colors.colorize_bit(inp) if colors else str(inp) for inp in inputs]
        if output is None:
            row.append(f"{colors.YELLOW}X{colors.RESET}" if colors else "X")
        else:
            row.append(colors.colorize_bit(output) if colors else str(output))
        formatted_rows.append(row)

    return format_table(headers, formatted_rows, colors)


def print_truth_table(table: TruthTable, colors: Optional[Colors] = None) -> None:
    print(format_truth_table(table, colors))


def save_truth_table(table: TruthTable, filepath: str, format_type: str = 'txt') -> None:
    if format_type == 'csv':
        headers = table.variable_names + ["F"]
        rows = [[str(i) for i in inputs] + ['X' if output is None else str(output)]
                for inputs, output in table.rows]
        save_table_csv(headers, rows, filepath)
    else:
        save_to_file(format_truth_table(table, colors=None), filepath)
