"""
Sokoban Solver using SAT (Boilerplate)
--------------------------------------
Instructions:
- Implement encoding of Sokoban into CNF.
- Use PySAT to solve the CNF and extract moves.
- Ensure constraints for player movement, box pushes, and goal conditions.

Grid Encoding:
- 'P' = Player
- 'B' = Box
- 'G' = Goal
- '#' = Wall
- '.' = Empty space
"""

from pysat.formula import CNF
from pysat.solvers import Solver

# Directions for movement
DIRS = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}


class SokobanEncoder:
    def __init__(self, grid, T):
        """
        Initialize encoder with grid and time limit.

        Args:
            grid (list[list[str]]): Sokoban grid.
            T (int): Max number of steps allowed.
        """
        self.grid = grid
        self.T = T
        self.N = len(grid)
        self.M = len(grid[0])

        self.goals = []
        self.boxes = []
        self.player_start = None
        self.walls = []  # to store all the walls

        # TODO: Parse grid to fill self.goals, self.boxes, self.player_start
        # also parses the walls
        self._parse_grid()

        self.num_boxes = len(self.boxes)
        self.cnf = CNF()

    def _parse_grid(self):
        """Parse grid to find player, boxes, and goals."""
        # TODO: Implement parsing logic

        for i in range(self.N):
            for j in range(self.M):
                if(self.grid[i][j]=="G"):
                    self.goals.append([i,j])
                elif (self.grid[i][j]=="B"):
                    self.boxes.append([i,j])
                elif (self.grid[i][j]=="P"):
                    self.player_start = [i,j]
                elif (self.grid[i][j]=="#"):
                    self.walls.append([i,j])

    # ---------------- Variable Encoding ----------------
    def var_player(self, x, y, t):
        """
        Variable ID for player at (x, y) at time t.
        """
        # TODO: Implement encoding scheme
        if(x>=self.N or y>=self.M or x<0 or y<0 or [x, y] in self.walls):
            return None
        
        # consider time starts at 0
        return ( (self.T+1) * (y + self.M * x) + t+1)

    def var_box(self, b, x, y, t):
        """
        Variable ID for box b at (x, y) at time t.
        """
        # TODO: Implement encoding scheme 
        if(x>=self.N or y>=self.M or x<0 or y<0 or [x, y] in self.walls):
            return None
        # consider time starts at 0 , boxes at 0
        return ( (self.T+1) * (y + self.M * x + (b+1) * self.M * self.N) + t+1)

    # ---------------- Encoding Logic ----------------
    # time from 0 second.

    def encode(self):
        """
        Build CNF constraints for Sokoban:
        - Initial state
        - Valid moves (player + box pushes)
        - Non-overlapping boxes
        - Goal condition at final timestep
        """
        cnf = self.cnf
        boxes = self.boxes
        grid = self.grid
        walls = self.walls
        T = self.T + 1 # because we can go till time t=T, the final state so t=[0,1...,T] so that
        #everywhere T+1 does not need to be written

        # TODO: Add constraints for:
        # Initial conditions : Player at its initial position at time=0, boxes at their initial position
        for i in range(self.num_boxes):
            cnf.append([self.var_box(i , boxes[i][0], boxes[i][1], 0)]) #initial position of all boxes
        cnf.append([self.var_player(self.player_start[0],self.player_start[1],0)]) #initial position of player

        # Non-overlap constraints
        # at any time box and player not on the same place
        for i in range(self.N):
            for j in range(self.M):
                if [i,j] in self.walls:
                    continue
                for t in range(T):
                    for l in range(self.num_boxes):
                        cnf.append([-self.var_box(l,i,j,t),-self.var_player(i,j,t)]) 

        # no two boxes overlap
        for l in range(self.num_boxes):
            for k in range(l+1,self.num_boxes):
                for t in range(T):
                    for i in range(self.N):
                        for j in range(self.M):
                            if [i,j] in walls:
                                continue
                            cnf.append([-self.var_box(l,i,j,t),-self.var_box(k,i,j,t)]) # no two boxes overlap

        # Goal conditions : each of the box on any of the goals at the end    
        for l in range(self.num_boxes):
            c1 = []
            for j in range(len(self.goals)):
                c1.append(self.var_box(l ,self.goals[j][0], self.goals[j][1], T-1 )) # box on any one goal
            cnf.append(c1)

        # Other conditions
        # player not at two different positions at the same time
        # at least at one position, at most at one position  
        for t in range(T):
            positions = []
            for i in range(self.N):
                for j in range(self.M):
                    if [i,j] not in self.walls:
                        positions.append(self.var_player(i,j,t))   

            cnf.append(positions) #at least one position

            for i in range(len(positions)):
                for j in range(i+1,len(positions)):
                    cnf.append([-positions[i],-positions[j]]) #at most one position
        
        # similarly, box not at two different positions at the same time
        for t in range(T):
            for l in range(self.num_boxes):
                boxpos = []
                for i in range(self.N):
                    for j in range(self.M):
                        if [i,j] not in self.walls:
                            boxpos.append(self.var_box(l,i,j,t))
                cnf.append(boxpos)  # a tleast one

                for i in range(len(boxpos)):
                    for j in range(i+1,len(boxpos)):
                        cnf.append([-boxpos[i],-boxpos[j]])  #at most one


        #player movement - move:
        for t in range(T-1):
            for i in range(self.N):
                for j in range(self.M):
                    if [i, j] in self.walls:
                        continue

                    pcurr = self.var_player(i,j,t)

                    c1=[self.var_player(i,j,t+1)]

                    for x,y in DIRS.values():
                        pnxt = self.var_player(i+x,j+y,t+1)
                        if pnxt is None:
                            continue
                        c1.append(pnxt)  # appending the adjacent position to the possible moves

                    cnf.append([-pcurr] + c1)

        #box movement
        for b in range(self.num_boxes):
            for t in range(T-1):
                for i in range(self.N):
                    for j in range(self.M):
                        if [i, j] in walls:
                            continue

                        bcurr = self.var_box(b,i,j,t)
                        bstay = self.var_box(b,i,j,t+1)
                        c1 = [-bcurr, bstay]  # box can move only to its adajcent cell or it remains put
                        
                        for x,y in DIRS.values():
                            bnxt = self.var_box(b,i+x,j+y,t+1) #new position when box pushed
                            pcurr = self.var_player(i-x,j-y,t) #player behind box
                            pnxt = self.var_player(i,j,t+1) #player if it pushes 
                            if bnxt is None or pcurr is None:
                                continue

                            c1.append(bnxt)
                            
                            # bcurr and bnxt implies player behind box at t
                            cnf.append([-bcurr,-bnxt,pcurr])

                            #bcurr and bnxt impies player in the old position of box at t+1
                            cnf.append([-bcurr,-bnxt,pnxt])

                            #bcurr and player behind box and player pushes implies box moves to the corresponding position
                            cnf.append([-bcurr,-pcurr,-pnxt,bnxt])

                            # bcurr and pcurr and player does not push then box stays put - redundant
                            # it is the same as the second one because if pnxt is false
                            # and bcurr is true then bnxt has to be false from the second condition
                            
                            # cnf.append([-bcurr,-pcurr,pnxt,bstay])
                        
                        cnf.append(c1) # box can move only in either of the 4 adjacent positions or stays put

        # if a box is on any goal, it remains there
        for b in range(self.num_boxes):
            for t in range(T-1):
                for [i,j] in self.goals:
                    cnf.append([-self.var_box(b,i,j,t),self.var_box(b,i,j,t+1)])
        
        return cnf



def decode(model, encoder):
    """
    Decode SAT model into list of moves ('U', 'D', 'L', 'R').

    Args:
        model (list[int]): Satisfying assignment from SAT solver.
        encoder (SokobanEncoder): Encoder object with grid info.

    Returns:
        list[str]: Sequence of moves.
    """
    N, M, T = encoder.N, encoder.M, encoder.T
    k = []
    player_pos = encoder.player_start
    # TODO: Map player positions at each timestep to movement directions
    for t in range(1,T+1):
        for i in range(N):
            for j in range(M):
                v = encoder.var_player(i,j,t)
                if v in model:
                    if player_pos[0]==i+1:
                        k.append('U')
                    elif player_pos[0]==i-1:
                        k.append('D')
                    elif player_pos[1]==j+1:
                        k.append('L')
                    elif player_pos[1]==j-1:
                        k.append('R')
                    player_pos = [i,j]
    # print(k)
    return k


def solve_sokoban(grid, T):
    """
    DO NOT MODIFY THIS FUNCTION.

    Solve Sokoban using SAT encoding.

    Args:
        grid (list[list[str]]): Sokoban grid.
        T (int): Max number of steps allowed.

    Returns:
        list[str] or "unsat": Move sequence or unsatisfiable.
    """
    encoder = SokobanEncoder(grid, T)
    cnf = encoder.encode()

    with Solver(name='g3') as solver:
        solver.append_formula(cnf)
        if not solver.solve():
            return -1

        model = solver.get_model()
        if not model:
            return -1

        return decode(model, encoder)


