import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import zadnui_algorithm as za
import genetic_algorithm as ga

class CuttingOptimizationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Оптимизация раскроя")
        
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(expand=True, fill='both', padx=5, pady=5)
        
        self.main_tab = ttk.Frame(self.notebook)
        self.instruction_tab = ttk.Frame(self.notebook)
        self.algorithm_tab = ttk.Frame(self.notebook)
        
        self.notebook.add(self.main_tab, text='Основная')
        self.notebook.add(self.instruction_tab, text='Инструкция')
        self.notebook.add(self.algorithm_tab, text='Алгоритмы')
        
        self.pieces = []
        self.saved_spaces = []
        self.offset_x = 0
        self.offset_y = 0
        self.scale = 1.0
        
        self.results_window = None
        
        self.setup_main_tab()
        self.setup_instruction_tab()
        self.setup_algorithm_tab()

    def setup_main_tab(self):
        main_paned = ttk.PanedWindow(self.main_tab, orient=tk.HORIZONTAL)
        main_paned.pack(fill='both', expand=True)
        
        left_panel = ttk.Frame(main_paned)
        main_paned.add(left_panel, weight=30)
        
        right_panel = ttk.Frame(main_paned)
        main_paned.add(right_panel, weight=70)
        
        sheet_frame = ttk.LabelFrame(left_panel, text="Рабочее пространство")
        sheet_frame.pack(fill='x', padx=5, pady=5)
        
        ttk.Label(sheet_frame, text="Ширина:").grid(row=0, column=0, padx=5, pady=5)
        self.width_entry = ttk.Entry(sheet_frame, width=10)
        self.width_entry.grid(row=0, column=1, padx=5, pady=5)
        self.width_entry.insert(0, "450")
        
        ttk.Label(sheet_frame, text="Высота:").grid(row=1, column=0, padx=5, pady=5)
        self.height_entry = ttk.Entry(sheet_frame, width=10)
        self.height_entry.grid(row=1, column=1, padx=5, pady=5)
        self.height_entry.insert(0, "1000")
        
        ttk.Label(sheet_frame, text="Толщина реза (эпсилон):").grid(row=2, column=0, padx=5, pady=5)
        self.kerf_entry = ttk.Entry(sheet_frame, width=10)
        self.kerf_entry.grid(row=2, column=1, padx=5, pady=5)
        self.kerf_entry.insert(0, "2")
        
        piece_frame = ttk.LabelFrame(left_panel, text="Параметры детали")
        piece_frame.pack(fill='x', padx=5, pady=5)
        
        ttk.Label(piece_frame, text="Ширина:").grid(row=0, column=0, padx=5, pady=5)
        self.piece_width_entry = ttk.Entry(piece_frame, width=10)
        self.piece_width_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(piece_frame, text="Высота:").grid(row=1, column=0, padx=5, pady=5)
        self.piece_height_entry = ttk.Entry(piece_frame, width=10)
        self.piece_height_entry.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(piece_frame, text="Кол-во:").grid(row=2, column=0, padx=5, pady=5)
        self.piece_count_entry = ttk.Entry(piece_frame, width=10)
        self.piece_count_entry.grid(row=2, column=1, padx=5, pady=5)
        
        piece_btn_frame = ttk.Frame(piece_frame)
        piece_btn_frame.grid(row=3, column=0, columnspan=2, pady=5)
        
        ttk.Button(piece_btn_frame, text="Добавить деталь", 
                  command=self.add_piece).grid(row=0, column=0, padx=5)
        ttk.Button(piece_btn_frame, text="Добавить тестовые детали", 
                  command=self.add_default_pieces).grid(row=0, column=1, padx=5)
        
        list_frame = ttk.LabelFrame(left_panel, text="Добавленные детали")
        list_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        list_scroll = ttk.Scrollbar(list_frame)
        list_scroll.pack(side='right', fill='y')
        
        self.pieces_listbox = tk.Listbox(list_frame, height=10)
        self.pieces_listbox.pack(side='left', fill='both', expand=True)
        
        self.pieces_listbox.config(yscrollcommand=list_scroll.set)
        list_scroll.config(command=self.pieces_listbox.yview)
        
        button_frame = ttk.Frame(left_panel)
        button_frame.pack(fill='x', padx=5, pady=5)
        
        genetic_params_frame = ttk.LabelFrame(button_frame, text="Параметры генетического алгоритма")
        genetic_params_frame.pack(fill='x', pady=2)
        
        ttk.Label(genetic_params_frame, text="Размер популяции:").grid(row=0, column=0, padx=5, pady=2)
        self.population_size_entry = ttk.Entry(genetic_params_frame, width=10)
        self.population_size_entry.grid(row=0, column=1, padx=5, pady=2)
        self.population_size_entry.insert(0, "50")
        
        ttk.Label(genetic_params_frame, text="Количество поколений:").grid(row=1, column=0, padx=5, pady=2)
        self.generations_entry = ttk.Entry(genetic_params_frame, width=10)
        self.generations_entry.grid(row=1, column=1, padx=5, pady=2)
        self.generations_entry.insert(0, "50")
        
        ttk.Button(button_frame, text="Жадный алгоритм", 
                  command=self.run_greedy_algorithm).pack(fill='x', pady=2)
        ttk.Button(button_frame, text="Генетический алгоритм", 
                  command=self.run_genetic_algorithm).pack(fill='x', pady=2)
        ttk.Button(button_frame, text="Очистить все", 
                  command=self.clear_all).pack(fill='x', pady=2)
        
        scale_frame = ttk.Frame(right_panel)
        scale_frame.pack(fill='x', padx=5, pady=5)
        
        ttk.Button(scale_frame, text="Увеличить", 
                  command=self.zoom_in).pack(side='left', padx=5)
        ttk.Button(scale_frame, text="Уменьшить", 
                  command=self.zoom_out).pack(side='left')
        
        canvas_frame = ttk.Frame(right_panel)
        canvas_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.canvas = tk.Canvas(canvas_frame, bg='white')
        self.canvas.pack(fill='both', expand=True)
        
        self.canvas.bind("<Configure>", lambda e: self.update_canvas())

    def setup_instruction_tab(self):
        instruction_text = """
        Инструкция по использованию программы:
        
        1. Введите размеры рабочего пространства (ширина и высота)
        2. Укажите толщину реза (эпсилон)
        3. Добавьте детали, указав их размеры и количество
        4. Выберите алгоритм размещения (жадный или генетический)
        5. Используйте кнопки масштабирования для удобного просмотра
        
        Работа с программой:
        - "Добавить деталь" - добавляет деталь с указанными размерами и количеством
        - "Добавить тестовые детали" - добавляет набор предопределенных деталей для тестирования
        - "Жадный алгоритм" - выполняет размещение деталей жадным алгоритмом
        - "Генетический алгоритм" - выполняет размещение деталей генетическим алгоритмом
        - "Очистить все" - очищает список деталей и холст
        - "Увеличить/Уменьшить" - изменяет масштаб отображения
        """
        
        text_widget = tk.Text(self.instruction_tab, wrap='word', padx=10, pady=10)
        text_widget.pack(expand=True, fill='both')
        text_widget.insert('1.0', instruction_text)
        text_widget.config(state='disabled')

    def setup_algorithm_tab(self):
        algorithm_text = """
        Описание алгоритмов:
        
        1. Жадный алгоритм гильотинного раскроя:
        
        - Принцип работы: последовательно размещает детали в порядке убывания их площади
        - Детали сортируются по площади от большей к меньшей
        - Каждая деталь размещается в первую подходящую позицию
        - Учитывается толщина реза (эпсилон) между деталями
        - После размещения детали оставшееся пространство разбивается на два прямоугольника
        - Детали могут размещаться как в исходной ориентации, так и с поворотом на 90°
        
        2. Генетический алгоритм гильотинного раскроя:
        
        - Использует эволюционный подход для оптимизации размещения деталей
        - Создает популяцию различных вариантов размещения
        - Варианты оцениваются по эффективности использования материала
        - Лучшие варианты "выживают" и создают новое поколение решений
        - Случайные мутации помогают избежать локальных оптимумов
        - Итеративно улучшает решение до достижения условия остановки
        """
        
        text_widget = tk.Text(self.algorithm_tab, wrap='word', padx=10, pady=10)
        text_widget.pack(expand=True, fill='both')
        text_widget.insert('1.0', algorithm_text)
        text_widget.config(state='disabled')

    def add_piece(self):
        try:
            width = int(self.piece_width_entry.get())
            height = int(self.piece_height_entry.get())
            count = int(self.piece_count_entry.get())
            
            if width <= 0 or height <= 0 or count <= 0:
                raise ValueError("Значения должны быть положительными")
                
            self.pieces.append((width, height, count))
            self.pieces_listbox.insert('end', f"Ширина: {width}, Высота: {height}, Кол-во: {count}")
            
            # Очищаем поля ввода
            self.piece_width_entry.delete(0, 'end')
            self.piece_height_entry.delete(0, 'end')
            self.piece_count_entry.delete(0, 'end')
            
        except ValueError as e:
            messagebox.showerror("Ошибка", "Введите корректные положительные числовые значения")

    def add_default_pieces(self):
        default_pieces = [
            (100, 100, 4),
            (50, 100, 7),
            (95, 27, 11),
            (40, 10, 15),
            (50, 15, 2),
            (20, 20, 9),
            (60, 40, 1),
        ]
        
        for piece in default_pieces:
            self.pieces.append(piece)
            self.pieces_listbox.insert('end', f"Ширина: {piece[0]}, Высота: {piece[1]}, Кол-во: {piece[2]}")

    def clear_all(self):
        self.pieces = []
        self.pieces_listbox.delete(0, 'end')
        self.canvas.delete('all')
        if hasattr(self, 'current_placements'):
            delattr(self, 'current_placements')
        if hasattr(self, 'last_algorithm'):
            delattr(self, 'last_algorithm')

    def run_greedy_algorithm(self):
        try:
            width = int(self.width_entry.get())
            height = int(self.height_entry.get())
            kerf = int(self.kerf_entry.get())
            
            if width <= 0 or height <= 0 or kerf < 0:
                raise ValueError("Некорректные значения размеров")
            
            if not self.pieces:
                messagebox.showwarning("Предупреждение", "Добавьте детали для размещения")
                return
                
            # Закрываем предыдущее окно результатов, если оно существует
            if self.results_window is not None and self.results_window.winfo_exists():
                self.results_window.destroy()
                self.results_window = None
                
            result = za.optimize_cut(width, height, kerf, self.pieces)
            
            if len(result) == 5:
                placements, not_placed_pieces, free_spaces, horizontal_cuts, vertical_cuts = result
                self.horizontal_cuts = horizontal_cuts
                self.vertical_cuts = vertical_cuts
            else:
                placements, not_placed_pieces, free_spaces = result
                self.horizontal_cuts = None
                self.vertical_cuts = None
            
            za.draw_canvas(self.canvas, width, height, placements, self.offset_x, self.offset_y, self.scale)
            
            self.last_algorithm = 'greedy'
            
            self.show_results(width, height, placements, not_placed_pieces, free_spaces)
            
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректные положительные значения для размеров")

    def run_genetic_algorithm(self):
        try:
            width = int(self.width_entry.get())
            height = int(self.height_entry.get())
            kerf = int(self.kerf_entry.get())
            
            population_size = int(self.population_size_entry.get())
            generations = int(self.generations_entry.get())
            
            if width <= 0 or height <= 0 or kerf < 0 or population_size <= 0 or generations <= 0:
                raise ValueError("Некорректные значения параметров")
            
            if not self.pieces:
                messagebox.showwarning("Предупреждение", "Добавьте детали для размещения")
                return
            
            # Закрываем предыдущее окно результатов, если оно существует
            if self.results_window is not None and self.results_window.winfo_exists():
                self.results_window.destroy()
                self.results_window = None
                
            wait_window = self.show_loading("Выполняется генетический алгоритм...")
            result = ga.genetic_cutting_algorithm(
                width, height, kerf, self.pieces, 
                population_size=population_size, 
                generations=generations
            )
            wait_window.destroy()
            
            if len(result) == 5:
                placements, not_placed_pieces, free_spaces, horizontal_cuts, vertical_cuts = result
                self.horizontal_cuts = horizontal_cuts
                self.vertical_cuts = vertical_cuts
            else:
                placements, not_placed_pieces, free_spaces = result
                self.horizontal_cuts = None
                self.vertical_cuts = None
            
            ga.draw_canvas(self.canvas, width, height, placements, self.offset_x, self.offset_y, self.scale)
            
            self.last_algorithm = 'genetic'
            
            self.show_results(width, height, placements, not_placed_pieces, free_spaces)
            
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректные положительные значения для параметров")

    def zoom_in(self):
        self.scale *= 1.2
        self.update_canvas()

    def zoom_out(self):
        self.scale /= 1.2
        self.update_canvas()

    def update_canvas(self):
        try:
            width = int(self.width_entry.get())
            height = int(self.height_entry.get())
            kerf = int(self.kerf_entry.get())
            
            if hasattr(self, 'current_placements'):
                if hasattr(self, 'last_algorithm') and self.last_algorithm == 'genetic':
                    ga.draw_canvas(self.canvas, width, height, self.current_placements, 
                                  self.offset_x, self.offset_y, self.scale)
                else:
                    za.draw_canvas(self.canvas, width, height, self.current_placements,
                              self.offset_x, self.offset_y, self.scale)
        except (ValueError, AttributeError):
            pass

    def show_results(self, width, height, placements, not_placed_pieces, free_spaces):
        self.current_placements = placements
        
        if self.results_window is None or not self.results_window.winfo_exists():
            self.results_window = tk.Toplevel(self.root)
            self.results_window.title("Результаты размещения")
            self.results_window.geometry("600x400")
        
            self.info_frame = ttk.LabelFrame(self.results_window, text="Информация о размещении")
            self.info_frame.pack(fill='x', padx=10, pady=10)
            
            self.placed_frame = ttk.LabelFrame(self.results_window, text="Размещённые детали")
            self.placed_frame.pack(fill='both', expand=True, padx=10, pady=5)
            
            self.not_placed_frame = ttk.LabelFrame(self.results_window, text="Неразмещённые детали")
            self.not_placed_frame.pack(fill='x', padx=10, pady=5)
        else:
            for widget in self.info_frame.winfo_children():
                widget.destroy()
            for widget in self.placed_frame.winfo_children():
                widget.destroy()
            for widget in self.not_placed_frame.winfo_children():
                widget.destroy()
        
        total_area = width * height
        used_area = sum(w * h for _, _, w, h, _ in placements)
        
        max_y = max((y + h for _, y, _, h, _ in placements), default=0)
        new_space_area = width * (height - max_y)
        
        waste_area = (max_y * width) - used_area
        
        if hasattr(self, 'horizontal_cuts') and self.horizontal_cuts is not None:
            cuts_info = f"\nГоризонтальных разрезов: {self.horizontal_cuts}"
            cuts_info += f"\nВертикальных разрезов: {self.vertical_cuts}"
        else:
            cuts_info = ""
        
        info_text = f"""
        Общая площадь листа: {total_area} кв. ед. (100%)
        Площадь размещённых деталей: {used_area} кв. ед. (
        Площадь нового пространства: {new_space_area} кв. ед.
        Отходы: {waste_area} кв. ед. ({round(waste_area * 100 / total_area, 2)}% от общей площади){cuts_info}
        """
        
        ttk.Label(self.info_frame, text=info_text, justify='left').pack(padx=10, pady=10)
        
        placed_scroll = ttk.Scrollbar(self.placed_frame)
        placed_scroll.pack(side='right', fill='y')
        
        placed_list = tk.Listbox(self.placed_frame)
        placed_list.pack(side='left', fill='both', expand=True)
        
        placed_list.config(yscrollcommand=placed_scroll.set)
        placed_scroll.config(command=placed_list.yview)
        
        for x, y, w, h, _ in placements:
            placed_list.insert('end', f"Деталь {w}x{h}, позиция: ({x}, {y})")
        
        if not_placed_pieces:
            for (piece_w, piece_h), count in not_placed_pieces.items():
                ttk.Label(self.not_placed_frame, 
                         text=f"Деталь {piece_w}x{piece_h}, количество: {count}").pack(padx=10, pady=2)
        else:
            ttk.Label(self.not_placed_frame, text="Все детали размещены").pack(padx=10, pady=2)

    def show_loading(self, message):
        wait_window = tk.Toplevel(self.root)
        wait_window.title("Пожалуйста, подождите")
        
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        window_width = 300
        window_height = 100
        x_coord = (screen_width - window_width) // 2
        y_coord = (screen_height - window_height) // 2
        
        wait_window.geometry(f"{window_width}x{window_height}+{x_coord}+{y_coord}")
        wait_window.resizable(False, False)
        wait_window.transient(self.root)
        wait_window.grab_set()
        
        ttk.Label(wait_window, text=message, font=("Arial", 12)).pack(pady=15)
        progress = ttk.Progressbar(wait_window, mode="indeterminate")
        progress.pack(fill="x", padx=20, pady=10)
        progress.start()
        
        wait_window.update()
        return wait_window


if __name__ == "__main__":
    root = tk.Tk()
    app = CuttingOptimizationApp(root)
    root.geometry("1200x700")
    root.mainloop()