"""
Алгоритм Дейкстры для многокритериальной оптимизации маршрутов.
Оптимизированная реализация с минимальным использованием памяти.
"""

import heapq
import math
from typing import List, Tuple, Dict, Callable, Optional


def dijkstra(
    graph: List[List[Tuple[int, int, int, int]]],
    start: int,
    end: int,
    weight_func: Callable[[Tuple[int, int, int]], int]
) -> Optional[Tuple[List[int], Dict[str, int]]]:
    """
    Алгоритм Дейкстры для поиска кратчайшего пути.
    
    Сложность: O(E + V log V)
    Память: O(V + E)
    
    Args:
        graph: список смежности [вершина] = [(сосед, длина, время, стоимость), ...]
        start: начальная вершина
        end: конечная вершина
        weight_func: функция вычисления веса по выбранному критерию
    
    Returns:
        (путь_как_список_ID, метрики_пути) или None если путь не найден
    """
    n = len(graph)
    if start >= n or end >= n:
        return None
    
    INF = float('inf')
    dist = [INF] * n
    prev = [-1] * n
    visited = [False] * n
    
    # Суммарные метрики для каждой вершины
    total_len = [0] * n
    total_time = [0] * n
    total_cost = [0] * n
    
    # Приоритетная очередь (расстояние, вершина)
    pq = []
    dist[start] = 0
    heapq.heappush(pq, (0, start))
    
    while pq:
        current_dist, u = heapq.heappop(pq)
        
        if visited[u] or current_dist > dist[u]:
            continue
        
        visited[u] = True
        
        # Ранняя остановка при достижении цели
        if u == end:
            break
        
        for v, length, time, cost in graph[u]:
            if visited[v]:
                continue
            
            # Вес по выбранному критерию
            edge_weight = weight_func((length, time, cost))
            new_dist = dist[u] + edge_weight
            
            if new_dist < dist[v]:
                dist[v] = new_dist
                prev[v] = u
                
                # Накопление всех метрик
                total_len[v] = total_len[u] + length
                total_time[v] = total_time[u] + time
                total_cost[v] = total_cost[u] + cost
                
                heapq.heappush(pq, (new_dist, v))
    
    # Путь не найден
    if dist[end] == INF:
        return None
    
    # Восстановление пути
    path = []
    current = end
    while current != -1:
        path.append(current)
        current = prev[current]
    path.reverse()
    
    # Метрики конечной точки
    metrics = {
        'Д': total_len[end],
        'В': total_time[end],
        'С': total_cost[end]
    }
    
    return path, metrics


def get_weight_func(criteria: str) -> Callable[[Tuple[int, int, int]], int]:
    """
    Создает функцию веса для указанного критерия.
    
    Args:
        criteria: 'Д' (длина), 'В' (время), 'С' (стоимость)
    
    Returns:
        Функция weight(length, time, cost) -> int
    """
    if criteria == 'Д':
        return lambda x: x[0]  # Длина
    elif criteria == 'В':
        return lambda x: x[1]  # Время
    elif criteria == 'С':
        return lambda x: x[2]  # Стоимость
    else:
        raise ValueError(f"Неизвестный критерий: {criteria}")