"""
Оптимизация маршрутов логистической компании.
Входные данные: input.txt
Выходные данные: output.txt
"""

import re
import sys
from typing import List, Tuple, Dict, Optional
from dijkstra import dijkstra, get_weight_func


def read_input(filepath: str) -> Tuple[Dict[str, int], List, List]:
    """
    Чтение и разбор входного файла.
    
    Returns:
        (city_to_id, roads, requests)
        city_to_id: {название_города: id}
        roads: [(id1, id2, длина, время, стоимость), ...]
        requests: [(город1, город2, [приоритет1, приоритет2, приоритет3]), ...]
    """
    city_to_id = {}
    roads = []
    requests = []
    section = None
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                
                # Секции файла
                if line == '[CITIES]':
                    section = 'CITIES'
                elif line == '[ROADS]':
                    section = 'ROADS'
                elif line == '[REQUESTS]':
                    section = 'REQUESTS'
                elif line.startswith('['):
                    continue
                
                # Обработка данных
                elif section == 'CITIES':
                    if ':' in line:
                        parts = line.split(':', 1)
                        if len(parts) == 2:
                            city_id = int(parts[0].strip())
                            city_name = parts[1].strip()
                            city_to_id[city_name] = city_id
                
                elif section == 'ROADS':
                    # Формат: ID1 - ID2: длина, время, стоимость
                    match = re.match(r'(\d+)\s*-\s*(\d+):\s*(\d+),\s*(\d+),\s*(\d+)', line)
                    if match:
                        id1, id2, length, time, cost = map(int, match.groups())
                        roads.append((id1, id2, length, time, cost))
                
                elif section == 'REQUESTS':
                    # Формат: Город1 -> Город2 | (Д,В,С)
                    if '->' in line and '|' in line:
                        cities_part, priorities_part = line.split('|', 1)
                        city1, city2 = map(str.strip, cities_part.split('->', 1))
                        
                        # Извлечение приоритетов
                        priorities_match = re.search(r'\(([ДВС]),([ДВС]),([ДВС])\)', priorities_part)
                        if priorities_match:
                            priorities = list(priorities_match.groups())
                            requests.append((city1, city2, priorities))
    
    except FileNotFoundError:
        print(f"Ошибка: файл '{filepath}' не найден", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Ошибка при чтении файла: {e}", file=sys.stderr)
        sys.exit(1)
    
    return city_to_id, roads, requests


def build_graph(city_to_id: Dict[str, int], roads: List) -> List[List[Tuple[int, int, int, int]]]:
    """
    Построение графа в виде списка смежности.
    
    Returns:
        graph[вершина] = [(сосед, длина, время, стоимость), ...]
    """
    # Определение размера графа
    max_id = max(city_to_id.values()) if city_to_id else 0
    for id1, id2, _, _, _ in roads:
        max_id = max(max_id, id1, id2)
    
    # Инициализация графа
    graph = [[] for _ in range(max_id + 1)]
    
    # Добавление рёбер (дороги двусторонние)
    for id1, id2, length, time, cost in roads:
        graph[id1].append((id2, length, time, cost))
        graph[id2].append((id1, length, time, cost))
    
    return graph


def find_all_routes(
    graph: List[List[Tuple[int, int, int, int]]],
    city_to_id: Dict[str, int],
    id_to_city: Dict[int, str],
    start_city: str,
    end_city: str
) -> Dict[str, Tuple[List[str], Dict[str, int]]]:
    """
    Находит маршруты по всем трём критериям.
    
    Returns:
        {
            'Д': (путь_как_список_названий, метрики),
            'В': (путь_как_список_названий, метрики),
            'С': (путь_как_список_названий, метрики)
        }
    """
    if start_city not in city_to_id:
        return {}
    if end_city not in city_to_id:
        return {}
    
    start_id = city_to_id[start_city]
    end_id = city_to_id[end_city]
    
    results = {}
    
    # Поиск по трём критериям
    for criteria in ['Д', 'В', 'С']:
        try:
            result = dijkstra(
                graph=graph,
                start=start_id,
                end=end_id,
                weight_func=get_weight_func(criteria)
            )
            
            if result:
                path_ids, metrics = result
                # Преобразование ID в названия
                path_names = [id_to_city[city_id] for city_id in path_ids]
                results[criteria] = (path_names, metrics)
        except:
            continue
    
    return results


def select_compromise(
    routes: Dict[str, Tuple[List[str], Dict[str, int]]],
    priorities: List[str]
) -> Optional[Tuple[str, List[str], Dict[str, int]]]:
    """
    Выбор компромиссного маршрута по приоритетам.
    """
    if not routes:
        return None
    
    # Выбор по приоритетам
    for priority in priorities:
        if priority in routes:
            path, metrics = routes[priority]
            return priority, path, metrics
    
    # Резервный выбор
    for criteria in ['Д', 'В', 'С']:
        if criteria in routes:
            path, metrics = routes[criteria]
            return criteria, path, metrics
    
    return None


def format_route(
    path: List[str],
    metrics: Dict[str, int],
    criteria: str,
    is_compromise: bool = False
) -> str:
    """
    Форматирование маршрута для вывода.
    """
    # Названия критериев
    criteria_names = {
        'Д': 'ДЛИНА',
        'В': 'ВРЕМЯ', 
        'С': 'СТОИМОСТЬ'
    }
    
    prefix = 'КОМПРОМИСС' if is_compromise else criteria_names.get(criteria, criteria)
    route_str = ' -> '.join(path)
    
    return f"{prefix}: {route_str} | Д={metrics['Д']}, В={metrics['В']}, С={metrics['С']}"


def write_output(filepath: str, all_results: List[List[str]]):
    """
    Запись результатов в файл.
    """
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            for i, request_results in enumerate(all_results):
                for line in request_results:
                    f.write(line + '\n')
                if i < len(all_results) - 1:
                    f.write('\n')
    except Exception as e:
        print(f"Ошибка при записи в файл: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    """
    Основная функция программы.
    """
    # Конфигурация
    INPUT_FILE = "input.txt"
    OUTPUT_FILE = "output.txt"
    
    # 1. Чтение входных данных
    try:
        city_to_id, roads, requests = read_input(INPUT_FILE)
    except SystemExit:
        return  # Выход при ошибке чтения
    
    if not city_to_id or not requests:
        print("Ошибка: недостаточно данных для обработки", file=sys.stderr)
        sys.exit(1)
    
    # Обратное отображение ID -> название
    id_to_city = {v: k for k, v in city_to_id.items()}
    
    # 2. Построение графа
    graph = build_graph(city_to_id, roads)
    
    # 3. Обработка всех запросов
    all_outputs = []
    
    for start_city, end_city, priorities in requests:
        # Поиск маршрутов по всем критериям
        routes = find_all_routes(graph, city_to_id, id_to_city, start_city, end_city)
        
        if not routes:
            # Если маршрут не найден
            all_outputs.append([f"Ошибка: маршрут '{start_city} -> {end_city}' не найден"])
            continue
        
        # Формирование вывода для трёх критериев
        request_output = []
        
        # Оптимальные маршруты
        for criteria in ['Д', 'В', 'С']:
            if criteria in routes:
                path, metrics = routes[criteria]
                request_output.append(format_route(path, metrics, criteria))
        
        # Компромиссный маршрут
        compromise = select_compromise(routes, priorities)
        if compromise:
            criteria, path, metrics = compromise
            request_output.append(format_route(path, metrics, criteria, is_compromise=True))
        
        all_outputs.append(request_output)
    
    # 4. Запись результатов
    write_output(OUTPUT_FILE, all_outputs)


if __name__ == "__main__":
    main()