import pygame

WIDTH, HEIGHT = 800, 850
MARGIN = 40
GRID_SIZE = WIDTH - (MARGIN * 2)

BIG_CELL   = GRID_SIZE // 3
SMALL_CELL = BIG_CELL  // 3

WHITE     = (255, 255, 255)
BLACK     = (0,   0,   0  )
GRID_DIM  = (60,  60,  60 )

X_COLOR   = (196, 30,  30 )
O_COLOR   = (40,  100, 220)

X_BG      = ( 80,  15,  15, 60)
O_BG      = ( 10,  30, 100, 60)

MAIN_W  = 6
THIN_W  = 2
MARK_W  = 5
BIG_W   = 16
GAP     = MAIN_W // 2 + 12


def draw_grid(screen):
    screen.fill(BLACK)
    big = GRID_SIZE // 3

    for i in (1, 2):
        x = MARGIN + i * big
        pygame.draw.line(screen, WHITE, (x, MARGIN), (x, MARGIN + GRID_SIZE), MAIN_W)
        y = MARGIN + i * big
        pygame.draw.line(screen, WHITE, (MARGIN, y), (MARGIN + GRID_SIZE, y), MAIN_W)

    for br in range(3):
        for bc in range(3):
            x0 = MARGIN + bc * big
            y0 = MARGIN + br * big
            for j in (1, 2):
                x = x0 + j * big // 3
                pygame.draw.line(screen, GRID_DIM, (x, y0 + GAP), (x, y0 + big - GAP), THIN_W)
                y = y0 + j * big // 3
                pygame.draw.line(screen, GRID_DIM, (x0 + GAP, y), (x0 + big - GAP, y), THIN_W)


def draw_marks(screen, boards):
    pad = SMALL_CELL // 5

    for b in range(9):
        br, bc = divmod(b, 3)
        x0 = MARGIN + bc * BIG_CELL
        y0 = MARGIN + br * BIG_CELL

        for c in range(9):
            cr, cc = divmod(c, 3)
            cx = x0 + cc * SMALL_CELL
            cy = y0 + cr * SMALL_CELL

            v = boards[b][c]
            if v == 0:
                continue

            if v == 1:
                pygame.draw.line(screen, X_COLOR,
                                 (cx + pad,              cy + pad),
                                 (cx + SMALL_CELL - pad, cy + SMALL_CELL - pad), MARK_W)
                pygame.draw.line(screen, X_COLOR,
                                 (cx + SMALL_CELL - pad, cy + pad),
                                 (cx + pad,              cy + SMALL_CELL - pad), MARK_W)
            else:
                rect = pygame.Rect(cx + pad, cy + pad,
                                   SMALL_CELL - 2*pad, SMALL_CELL - 2*pad)
                pygame.draw.ellipse(screen, O_COLOR, rect, MARK_W)


def draw_big_marks(screen, main_board):
    pad = 12

    for b in range(9):
        winner = main_board[b]
        if winner == 0:
            continue

        br, bc = divmod(b, 3)
        x0 = MARGIN + bc * BIG_CELL
        y0 = MARGIN + br * BIG_CELL

        bg_color = X_BG if winner == 1 else O_BG
        bg_surf  = pygame.Surface((BIG_CELL, BIG_CELL), pygame.SRCALPHA)
        bg_surf.fill(bg_color)
        screen.blit(bg_surf, (x0, y0))

        left   = x0 + pad
        top    = y0 + pad
        right  = x0 + BIG_CELL - pad
        bottom = y0 + BIG_CELL - pad
        color  = X_COLOR if winner == 1 else O_COLOR

        if winner == 1:
            pygame.draw.line(screen, color, (left, top),   (right, bottom), BIG_W)
            pygame.draw.line(screen, color, (right, top),  (left,  bottom), BIG_W)
        else:
            rect = pygame.Rect(left, top, right - left, bottom - top)
            pygame.draw.ellipse(screen, color, rect, BIG_W)


def draw_playable_tint(screen, boards_to_tint, alpha=50):
    inset = 2
    for b in boards_to_tint:
        br, bc = divmod(b, 3)
        x0 = MARGIN + bc * BIG_CELL
        y0 = MARGIN + br * BIG_CELL
        overlay = pygame.Surface((BIG_CELL - 2*inset, BIG_CELL - 2*inset), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, alpha))
        screen.blit(overlay, (x0 + inset, y0 + inset))


def draw_banner(screen, text):
    strip_h = 64
    overlay = pygame.Surface((WIDTH, strip_h), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    font = pygame.font.SysFont(None, 44)
    surf = font.render(text, True, WHITE)
    rect = surf.get_rect(center=(WIDTH // 2, strip_h // 2))
    screen.blit(surf, rect.topleft)