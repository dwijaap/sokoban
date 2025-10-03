"""
sudoku_solver.py

Implement the function `solve_sudoku(grid: List[List[int]]) -> List[List[int]]` using a SAT solver from PySAT.
"""

from pysat.formula import CNF
from pysat.solvers import Solver
from typing import List

def solve_sudoku(grid: List[List[int]]) -> List[List[int]]:
    """Solves a Sudoku puzzle using a SAT solver. Input is a 2D grid with 0s for blanks."""
    cnf = CNF()

     # each cell has one value
    for row in range(9):
        for col in range(9):
            
            var = [(row+1) * 100 + (col+1) * 10 + val for val in range(1, 10)]
            cnf.append(var)  

            for i in range(9):
                for j in range(i+1, 9):
                    cnf.append([-var[i], -var[j]])
     #  init conditions     
    for row in range(9):
        for col in range(9):
            if grid[row][col] != 0:
                val = grid[row][col]
                var = (row+1) * 100 + (col+1) * 10 + val
                cnf.append([var])

     # rows have all numbers
    for row in range(9):
        for val in range(9):
            var = [(row+1) * 100 +(val+1) +  col*10 for col in range(1, 10)]
            cnf.append(var)  
    # cols have all numbers
    for col in range(9):
        for val in range(9):
            var = [10*(col+1) +(val+1) + row*100 for row in range(1, 10)]
            cnf.append(var)  
    # 3*3 have all numbers
    for box_row in range(0, 9, 3):
        for box_col in range(0, 9, 3):
            
            for val in range(9):
                var=[]
                for r in range(box_row, box_row+3):
                    for c in range(box_col, box_col+3):
                        var.append( 100  * (r+1) + 10*(c+1) +(val+1))
                cnf.append(var) 
    with Solver(bootstrap_with=cnf) as solver:
        if solver.solve():
            model = solver.get_model()
            solution = [[0]*9 for _ in range(9)]
            for a in model:
                if a > 0:
                    val = a % 10
                    col = (a // 10) % 10 - 1
                    row = (a // 100) - 1
                    solution[row][col] = val
            return solution
        return None 