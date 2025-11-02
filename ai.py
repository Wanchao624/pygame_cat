from collections import deque

def find_path(grid, start_pos, end_pos):
    
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0

    if not (0 <= start_pos[1] < height and 0 <= start_pos[0] < width and grid[start_pos[1]][start_pos[0]] == 0):
        return [] 
    if not (0 <= end_pos[1] < height and 0 <= end_pos[0] < width):
        return [] 

    queue = deque([start_pos])
    visited = {start_pos}
    parent = {start_pos: None}
    directions = [(0, -1), (0, 1), (-1, 0), (1, 0)] 

    path_found = False
    while queue:
        current_node = queue.popleft()
        if current_node == end_pos:
            path_found = True
            break 

        for dx, dy in directions:
            next_x, next_y = current_node[0] + dx, current_node[1] + dy
            next_node = (next_x, next_y)

            if 0 <= next_y < height and 0 <= next_x < width:
                if grid[next_y][next_x] == 0 and next_node not in visited:
                    visited.add(next_node)
                    parent[next_node] = current_node
                    queue.append(next_node)
    
    path = []
    if not path_found:
        return [] 
        
    temp = end_pos
    while temp is not None:
        path.append(temp)
        temp = parent.get(temp) 
    
    path.reverse()
    
    if path:
        path.pop(0) 
        
    return path