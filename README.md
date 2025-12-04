https://maze-solver-boop.onrender.com/



DFS implementation
find any valid route from the start to the end, basically fuck efficiency and it just really needs a solution


**dfs()** calls **find_value** to locate start/end cells, builds **visited** matrix and keeps the empty **path** list to record the route

**recursive helper**
skip cells that are wells, already visited, or outside the grid
mark the cell as visited and append it to **path**
otherwise try each direction in the fixed order
Up -> Right -> Down -> Left 

finally returns the shortest path list and how many cells were expanded
time complexity O(rows * cols)


**whats so different??**
dfs is fast to implement, uses recursion, and just produces... a path. it will literally do fuck all until it finds an exit

bfs explores the maze layer by layer ensuring the first time it hits the end is the shortest path measured in steps, but it needs more memory due to the usage of a queue and parent pointers, but it is the most optimal solution


**how to run**
run serve.py in terminal
python serve.py
go to localhost

press run solver to regenerate random mazes

