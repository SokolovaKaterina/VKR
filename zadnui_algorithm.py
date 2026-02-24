import random

def random_color():
    """Генерирует случайный цвет в формате HEX."""
    return f"#{random.randint(0, 0xFFFFFF):06x}"

def optimize_cut(width, height, kerf, pieces):
    """
    Жадный алгоритм гильотинного раскроя.
    
    Args:
        width (int): Ширина листа
        height (int): Высота листа
        kerf (int): Толщина реза (эпсилон)
        pieces (list): Список кортежей (ширина, высота, количество) для каждой детали
        
    Returns:
        tuple: (размещения, неразмещенные_детали, свободные_пространства, горизонтальные_разрезы, вертикальные_разрезы)
    """
    placements = []
    free_spaces = [(0, 0, width, height)]

    pieces = sorted(pieces, key=lambda x: x[0] * x[1], reverse=True)
    not_placed_pieces = {}
    
    horizontal_cuts = 0
    vertical_cuts = 0

    for piece_width, piece_height, count in pieces:
        for _ in range(count):
            placed = False
            for rotate in [False, True]:
                w, h = (piece_height, piece_width) if rotate else (piece_width, piece_height)
                for space in free_spaces:
                    x, y, space_width, space_height = space
                    if w <= space_width and h <= space_height:
                        placements.append((x, y, w, h, random_color()))
                        free_spaces.remove(space)

                        if space_width - w - kerf > 0:
                            free_spaces.append((x + w + kerf, y, space_width - w - kerf, h))
                            vertical_cuts += 1
                        if space_height - h - kerf > 0:
                            free_spaces.append((x, y + h + kerf, space_width, space_height - h - kerf))
                            horizontal_cuts += 1

                        free_spaces = sorted(free_spaces, key=lambda s: (s[1], s[0]))
                        placed = True
                        break
                if placed:
                    break
            if not placed:
                if (piece_width, piece_height) in not_placed_pieces:
                    not_placed_pieces[(piece_width, piece_height)] += 1
                else:
                    not_placed_pieces[(piece_width, piece_height)] = 1
    
    print(f"Жадный алгоритм: Горизонтальных разрезов = {horizontal_cuts}, Вертикальных разрезов = {vertical_cuts}")
    return placements, not_placed_pieces, free_spaces, horizontal_cuts, vertical_cuts

def draw_canvas(canvas, width, height, placements, offset_x, offset_y, scale):
    """
    Отрисовывает размещение деталей на холсте.
    
    Args:
        canvas: Холст tkinter
        width, height: Размеры листа
        placements: Список размещений деталей
        offset_x, offset_y: Смещение при отрисовке
        scale: Масштаб отображения
    """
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