from sudoku.grid import UNITS, Grid

DIGITS = frozenset(range(1, 10))


def candidates(grid: Grid, row: int, col: int) -> set[int]:
    used = set(grid[row])
    used.update(grid[r][col] for r in range(9))
    br, bc = row - row % 3, col - col % 3
    used.update(grid[r][c] for r in range(br, br + 3) for c in range(bc, bc + 3))
    return DIGITS - used


def has_conflicts(grid: Grid) -> bool:
    for unit in UNITS:
        digits = [grid[r][c] for r, c in unit if grid[r][c]]
        if len(digits) != len(set(digits)):
            return True
    return False


def solve(grid: Grid) -> Grid | None:
    if has_conflicts(grid):
        return None
    grid = [row[:] for row in grid]
    return grid if _search(grid) else None


def _search(grid: Grid) -> bool:
    best = None
    for r in range(9):
        for c in range(9):
            if grid[r][c]:
                continue
            options = candidates(grid, r, c)
            if not options:
                return False
            if best is None or len(options) < len(best[2]):
                best = (r, c, options)

    if best is None:
        return True

    r, c, options = best
    for digit in options:
        grid[r][c] = digit
        if _search(grid):
            return True
    grid[r][c] = 0
    return False
