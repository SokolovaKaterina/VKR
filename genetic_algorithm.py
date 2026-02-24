import random
import math
import copy

class GeneticCuttingAlgorithm:
    def __init__(self, sheet_width, sheet_height, kerf, pieces, population_size=100, generations=100,
                 mutation_rate=0.1, crossover_rate=0.7, elite_size=5):
        self.sheet_width = sheet_width
        self.sheet_height = sheet_height
        self.kerf = kerf
        self.pieces = pieces

        self.piece_types = [(width, height) for width, height, _ in pieces]
        
        self.piece_counts = {(width, height): count for width, height, count in pieces}

        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.elite_size = elite_size

        self.best_solution = None
        self.best_fitness = 0
        self.placements = []
        self.not_placed_pieces = {}
        self.free_spaces = []

    def run(self):
        population = self.initialize_population()

        for generation in range(self.generations):
            fitness_scores = [self.calculate_fitness(individual) for individual in population]

            best_idx = fitness_scores.index(max(fitness_scores))
            current_best = population[best_idx]
            current_best_fitness = fitness_scores[best_idx]

            if current_best_fitness > self.best_fitness:
                self.best_fitness = current_best_fitness
                self.best_solution = copy.deepcopy(current_best)

            new_population = []

            elite_indices = sorted(range(len(fitness_scores)), key=lambda i: fitness_scores[i], reverse=True)[:self.elite_size]
            for idx in elite_indices:
                new_population.append(copy.deepcopy(population[idx]))

            while len(new_population) < self.population_size:
                parent1 = self.tournament_selection(population, fitness_scores)
                parent2 = self.tournament_selection(population, fitness_scores)

                if random.random() < self.crossover_rate:
                    child1, child2 = self.crossover(parent1, parent2)
                else:
                    child1, child2 = copy.deepcopy(parent1), copy.deepcopy(parent2)

                if random.random() < self.mutation_rate:
                    self.mutate(child1)
                if random.random() < self.mutation_rate:
                    self.mutate(child2)

                new_population.append(child1)
                if len(new_population) < self.population_size:
                    new_population.append(child2)

            population = new_population

            if generation % 10 == 0:
                avg_fitness = sum(fitness_scores) / len(fitness_scores)
                horizontal_cuts = population[best_idx].get('horizontal_cuts', 0)
                vertical_cuts = population[best_idx].get('vertical_cuts', 0)
                print(f"Поколение {generation}: Лучшая приспособленность = {current_best_fitness:.4f}, Средняя = {avg_fitness:.4f}, Гориз.разрезов = {horizontal_cuts}, Верт.разрезов = {vertical_cuts}")

        self.process_best_solution()
        return self.placements, self.not_placed_pieces, self.free_spaces

    def initialize_population(self):
        population = []
        for _ in range(self.population_size):
            individual = {
                'type_sequence': random.sample(range(len(self.piece_types)), len(self.piece_types)),
                'placements': [] 
            }
            population.append(individual)
        return population

    def calculate_fitness(self, individual):
        individual['placements'] = []

        free_spaces = [(0, 0, self.sheet_width, self.sheet_height)]
        total_placed_area = 0
        placed_pieces_count = 0
        total_pieces_count = sum(self.piece_counts.values())
        
        horizontal_cuts = 0
        vertical_cuts = 0
        
        for type_idx in individual['type_sequence']:
            piece_type = self.piece_types[type_idx]
            piece_width, piece_height = piece_type
            
            original_type = self.piece_types[type_idx]
            pieces_of_type_left = self.piece_counts[original_type]
            
            while pieces_of_type_left > 0:
                placed = False
                best_space = None
                best_space_idx = -1
                min_horizontal_cuts = float('inf')
                best_rotation = False
                best_space_usage = 0
                
                for i, space in enumerate(free_spaces):
                    x, y, space_width, space_height = space
                    
                    for rotate in [False, True]:
                        w, h = (piece_height, piece_width) if rotate else (piece_width, piece_height)
                        
                        if w <= space_width and h <= space_height:
                            new_horizontal_cuts = 0
                            
                            if space_height - h - self.kerf > 0:
                                new_horizontal_cuts += 1
                            
                            space_usage = (w * h) / (space_width * space_height)
                            
                            if new_horizontal_cuts < min_horizontal_cuts or \
                               (new_horizontal_cuts == min_horizontal_cuts and 
                                space_usage > best_space_usage):
                                min_horizontal_cuts = new_horizontal_cuts
                                best_space = space
                                best_space_idx = i
                                best_rotation = rotate
                                best_space_usage = space_usage
                
                if best_space is not None:
                    x, y, space_width, space_height = best_space
                    
                    w, h = (piece_height, piece_width) if best_rotation else (piece_width, piece_height)
                    
                    individual['placements'].append((x, y, w, h))
                    total_placed_area += w * h
                    placed_pieces_count += 1
                    
                    free_spaces.pop(best_space_idx)
                    
                    if space_width - w - self.kerf > 0:
                        free_spaces.append((x + w + self.kerf, y, space_width - w - self.kerf, h))
                        vertical_cuts += 1
                    
                    if space_height - h - self.kerf > 0:
                        free_spaces.append((x, y + h + self.kerf, space_width, space_height - h - self.kerf))
                        horizontal_cuts += 1
                    
                    free_spaces.sort(key=lambda s: (s[1], s[0]))
                    
                    placed = True
                    pieces_of_type_left -= 1
                else:
                    break
                
                if not placed:
                    break

        fitness = total_placed_area / (self.sheet_width * self.sheet_height)
        
        placement_ratio = placed_pieces_count / total_pieces_count
        fitness += 0.2 * placement_ratio
        
        horizontal_cuts_penalty = 0.01 * horizontal_cuts
        fitness -= horizontal_cuts_penalty
        
        individual['horizontal_cuts'] = horizontal_cuts
        individual['vertical_cuts'] = vertical_cuts
        
        return fitness

    def tournament_selection(self, population, fitness_scores, tournament_size=3):
        tournament_indices = random.sample(range(len(population)), tournament_size)
        tournament_fitness = [fitness_scores[i] for i in tournament_indices]
        winner_idx = tournament_indices[tournament_fitness.index(max(tournament_fitness))]
        return population[winner_idx]

    def crossover(self, parent1, parent2):
        child1 = {
            'type_sequence': [-1] * len(parent1['type_sequence']),
            'placements': []
        }
        child2 = {
            'type_sequence': [-1] * len(parent2['type_sequence']),
            'placements': []
        }
        
        crossover_point1 = random.randint(0, len(parent1['type_sequence']) - 1)
        crossover_point2 = random.randint(crossover_point1, len(parent1['type_sequence']) - 1)
        
        for i in range(crossover_point1, crossover_point2 + 1):
            child1['type_sequence'][i] = parent1['type_sequence'][i]
            child2['type_sequence'][i] = parent2['type_sequence'][i]
        
        self.fill_remaining_genes(parent2['type_sequence'], child1['type_sequence'], crossover_point1, crossover_point2)
        self.fill_remaining_genes(parent1['type_sequence'], child2['type_sequence'], crossover_point1, crossover_point2)
        
        return child1, child2

    def fill_remaining_genes(self, parent_sequence, child_sequence, start, end):
        idx = 0
        for i in range(len(child_sequence)):
            if i < start or i > end:
                while parent_sequence[idx] in child_sequence:
                    idx += 1
                child_sequence[i] = parent_sequence[idx]
                idx += 1

    def mutate(self, individual):
        idx1, idx2 = random.sample(range(len(individual['type_sequence'])), 2)
        individual['type_sequence'][idx1], individual['type_sequence'][idx2] = individual['type_sequence'][idx2], individual['type_sequence'][idx1]

    def process_best_solution(self):
        if not self.best_solution:
            return
        
        self.placements = []
        for x, y, w, h in self.best_solution['placements']:
            self.placements.append((x, y, w, h, self.random_color()))
        
        self.horizontal_cuts = self.best_solution.get('horizontal_cuts', 0)
        self.vertical_cuts = self.best_solution.get('vertical_cuts', 0)
        
        print(f"Итоговое решение: Горизонтальных разрезов = {self.horizontal_cuts}, Вертикальных разрезов = {self.vertical_cuts}")
        
        self.not_placed_pieces = {}
        
        remaining_pieces = self.piece_counts.copy()
        
        for x, y, w, h, _ in self.placements:
            piece_type = (w, h)
            
            if piece_type in remaining_pieces:
                remaining_pieces[piece_type] -= 1
            else:
                rotated_type = (h, w)
                if rotated_type in remaining_pieces:
                    remaining_pieces[rotated_type] -= 1
        
        for piece_type, count in remaining_pieces.items():
            if count > 0:
                self.not_placed_pieces[piece_type] = count
        
        self.free_spaces = []
        all_spaces = [(0, 0, self.sheet_width, self.sheet_height)]
        
        for x, y, w, h, _ in self.placements:
            new_all_spaces = []
            
            for space_x, space_y, space_w, space_h in all_spaces:
                if (x < space_x + space_w and x + w > space_x and
                    y < space_y + space_h and y + h > space_y):
                    
                    if space_x < x:
                        new_all_spaces.append((space_x, space_y, x - space_x, space_h))
                    if space_x + space_w > x + w:
                        new_all_spaces.append((x + w, space_y, space_x + space_w - (x + w), space_h))
                    if space_y < y:
                        new_all_spaces.append((space_x, space_y, space_w, y - space_y))
                    if space_y + space_h > y + h:
                        new_all_spaces.append((space_x, y + h, space_w, space_y + space_h - (y + h)))
                else:
                    new_all_spaces.append((space_x, space_y, space_w, space_h))
            
            all_spaces = new_all_spaces
        
        self.free_spaces = [(x, y, w, h) for x, y, w, h in all_spaces if w > self.kerf and h > self.kerf]

    def random_color(self):
        return f"#{random.randint(0, 0xFFFFFF):06x}"


def genetic_cutting_algorithm(width, height, kerf, pieces, population_size=50, generations=50):
    algorithm = GeneticCuttingAlgorithm(width, height, kerf, pieces, 
                                        population_size=population_size, 
                                        generations=generations)
    placements, not_placed_pieces, free_spaces = algorithm.run()
    return placements, not_placed_pieces, free_spaces, algorithm.horizontal_cuts, algorithm.vertical_cuts


def draw_canvas(canvas, width, height, placements, offset_x, offset_y, scale):
    canvas.delete("all")
    canvas.create_rectangle(0, 0, width * scale, height * scale, outline="black", width=2)

    cuts_horizontal = set()
    
    for x, y, w, h, _ in placements:
        cuts_horizontal.add(y + h)
    
    for y in cuts_horizontal:
        if y < height:  
            canvas.create_line(
                0, (y + offset_y) * scale,
                width * scale, (y + offset_y) * scale,
                fill="blue", dash=(4, 4), width=1
            )

    for x, y, w, h, color in placements:
        canvas.create_rectangle(
            (x + offset_x) * scale,
            (y + offset_y) * scale,
            (x + w + offset_x) * scale,
            (y + h + offset_y) * scale,
            fill=color,
            outline="black"
        )
        canvas.create_text(
            (x + w / 2 + offset_x) * scale,
            (y + h / 2 + offset_y) * scale,
            text=f"{w}x{h}",
            fill="black"
        )
