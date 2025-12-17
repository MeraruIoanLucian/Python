from typing import List, Set, Optional, FrozenSet
from dataclasses import dataclass
from .parser import ParsedFunction
from .utils import Colors


@dataclass
class Implicant:
    minterms: FrozenSet[int]
    mask: int
    value: int
    num_variables: int

    @property
    def size(self) -> int:
        return len(self.minterms)

    def covers(self, minterm: int) -> bool:
        return minterm in self.minterms

    def to_term_dnf(self, var_names: List[str]) -> str:
        parts = []
        for i in range(self.num_variables):
            bit_pos = self.num_variables - 1 - i
            bit_mask = 1 << bit_pos
            if self.mask & bit_mask:
                parts.append(var_names[i] if self.value & bit_mask else f"{var_names[i]}'")
        return "".join(parts) if parts else "1"

    def to_term_cnf(self, var_names: List[str]) -> str:
        parts = []
        for i in range(self.num_variables):
            bit_pos = self.num_variables - 1 - i
            bit_mask = 1 << bit_pos
            if self.mask & bit_mask:
                parts.append(f"{var_names[i]}'" if self.value & bit_mask else var_names[i])
        if not parts:
            return "0"
        return f"({' + '.join(parts)})" if len(parts) > 1 else parts[0]


@dataclass
class MinimizationResult:
    prime_implicants: List[Implicant]
    essential_implicants: List[Implicant]
    dnf_expression: str
    cnf_expression: str
    minterms: Set[int]
    maxterms: Set[int]
    dont_cares: Set[int]
    num_variables: int
    is_constant: Optional[bool] = None


def minimize(func: ParsedFunction, var_names: Optional[List[str]] = None) -> MinimizationResult:
    n = func.num_variables
    if var_names is None:
        var_names = list("ABCD"[:n])

    all_possible = set(range(2 ** n))

    if not func.minterms and not func.dont_cares:
        return MinimizationResult([], [], "0", "0", set(), all_possible, set(), n, is_constant=False)

    maxterms = all_possible - func.minterms - func.dont_cares

    if not maxterms and not func.dont_cares:
        return MinimizationResult([], [], "1", "1", func.minterms, set(), set(), n, is_constant=True)

    dnf_primes = quine_mccluskey(func.minterms | func.dont_cares, n)
    dnf_essential = find_essential_implicants(dnf_primes, func.minterms)
    dnf_expr = format_dnf(dnf_essential, var_names)

    if maxterms:
        cnf_primes = quine_mccluskey(maxterms | func.dont_cares, n)
        cnf_essential = find_essential_implicants(cnf_primes, maxterms)
        cnf_expr = format_cnf(cnf_essential, var_names)
    else:
        cnf_expr = "1"

    return MinimizationResult(dnf_primes, dnf_essential, dnf_expr, cnf_expr, func.minterms, maxterms, func.dont_cares, n)


def quine_mccluskey(terms: Set[int], num_variables: int) -> List[Implicant]:
    if not terms:
        return []

    n = num_variables
    groups = {}
    full_mask = (1 << n) - 1

    for term in terms:
        ones = bin(term).count('1')
        if ones not in groups:
            groups[ones] = set()
        groups[ones].add((term, full_mask, frozenset([term])))

    prime_implicants = []

    while groups:
        new_groups = {}
        used = set()
        sorted_keys = sorted(groups.keys())

        for i in range(len(sorted_keys) - 1):
            k1, k2 = sorted_keys[i], sorted_keys[i + 1]
            if k2 - k1 != 1:
                continue

            for val1, mask1, minterms1 in groups[k1]:
                for val2, mask2, minterms2 in groups[k2]:
                    if mask1 != mask2:
                        continue
                    diff = val1 ^ val2
                    if diff and (diff & (diff - 1)) == 0 and (diff & mask1):
                        new_val = val1 & val2
                        new_mask = mask1 & ~diff
                        combined = minterms1 | minterms2
                        ones = bin(new_val & new_mask).count('1')
                        if ones not in new_groups:
                            new_groups[ones] = set()
                        new_groups[ones].add((new_val, new_mask, combined))
                        used.add((val1, mask1, minterms1))
                        used.add((val2, mask2, minterms2))

        for group in groups.values():
            for item in group:
                if item not in used:
                    val, mask, minterms = item
                    prime_implicants.append(Implicant(minterms=minterms, mask=mask, value=val, num_variables=n))

        groups = new_groups

    return prime_implicants


def find_essential_implicants(primes: List[Implicant], minterms_to_cover: Set[int]) -> List[Implicant]:
    if not minterms_to_cover or not primes:
        return []

    essential = []
    remaining = set(minterms_to_cover)
    remaining_primes = list(primes)

    changed = True
    while changed and remaining:
        changed = False
        for minterm in list(remaining):
            covering = [p for p in remaining_primes if p.covers(minterm)]
            if len(covering) == 1:
                imp = covering[0]
                essential.append(imp)
                remaining -= imp.minterms
                remaining_primes.remove(imp)
                changed = True
                break

    while remaining and remaining_primes:
        best = max(remaining_primes, key=lambda p: len(p.minterms & remaining))
        if not (best.minterms & remaining):
            break
        essential.append(best)
        remaining -= best.minterms
        remaining_primes.remove(best)

    return essential


def format_dnf(implicants: List[Implicant], var_names: List[str]) -> str:
    if not implicants:
        return "0"
    terms = [imp.to_term_dnf(var_names) for imp in implicants]
    return "1" if len(terms) == 1 and terms[0] == "1" else " + ".join(terms)


def format_cnf(implicants: List[Implicant], var_names: List[str]) -> str:
    if not implicants:
        return "1"
    return " · ".join(imp.to_term_cnf(var_names) for imp in implicants)


def format_kmap(func: ParsedFunction, colors: Optional[Colors] = None) -> str:
    n = func.num_variables
    var_names = list("ABCD"[:n])
    lines = []

    def colorize(char, color):
        if not colors:
            return char
        c = {'green': colors.GREEN, 'red': colors.RED, 'yellow': colors.YELLOW}.get(color, '')
        return f"{c}{char}{colors.RESET}"

    def get_cell(idx):
        if idx in func.minterms:
            return colorize("1", 'green')
        elif idx in func.dont_cares:
            return colorize("X", 'yellow')
        return colorize("0", 'red')

    col_order = [0, 1, 3, 2]

    if n == 3:
        lines.append(f"     {var_names[1]}{var_names[2]}")
        lines.append(f" {var_names[0]}   00  01  11  10")
        lines.append("    ┌───┬───┬───┬───┐")
        for a in range(2):
            row = [get_cell((a << 2) | bc) for bc in col_order]
            lines.append(f"  {a} │ {row[0]} │ {row[1]} │ {row[2]} │ {row[3]} │")
            if a == 0:
                lines.append("    ├───┼───┼───┼───┤")
        lines.append("    └───┴───┴───┴───┘")

    elif n == 4:
        row_order = [0, 1, 3, 2]
        lines.append(f"      {var_names[2]}{var_names[3]}")
        lines.append(f" {var_names[0]}{var_names[1]}   00  01  11  10")
        lines.append("     ┌───┬───┬───┬───┐")
        for i, ab in enumerate(row_order):
            row = [get_cell((ab << 2) | cd) for cd in col_order]
            ab_str = f"{(ab >> 1) & 1}{ab & 1}"
            lines.append(f"  {ab_str} │ {row[0]} │ {row[1]} │ {row[2]} │ {row[3]} │")
            if i < 3:
                lines.append("     ├───┼───┼───┼───┤")
        lines.append("     └───┴───┴───┴───┘")

    return "\n".join(lines)
