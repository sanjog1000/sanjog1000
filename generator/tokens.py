"""Design tokens. Every component reads colour, radius and spacing from here.

Semantic colour rule used throughout the artwork:
    BLUE   = implemented, measured, or actively executing
    VIOLET = memory / cache state, or work that is planned or conceptual
    ICE    = primary text;  MUTED / DIM = secondary and tertiary text
"""

# surfaces (graphite)
BG = "#07090F"        # canvas
PANEL = "#0B0F18"     # card fill
PANEL2 = "#10141F"    # raised blocks
CELL = "#131A2A"      # floorplan cells
LINE = "#161E2E"      # internal dividers
LINE2 = "#202B42"     # borders, routing base
TRACE = "#17233B"     # un-energised routing / tracks

# signal colours
BLUE = "#478BFF"
BLUE_HI = "#8DB7FF"
BLUE_DEEP = "#1F4FA8"
VIOLET = "#8B5CF6"
VIOLET_HI = "#B79CFF"
VIOLET_DEEP = "#4C2E9B"

# text ramp
ICE = "#F1F5FF"
SOFT = "#CBD3E3"
MUTED = "#98A4B8"
DIM = "#717E96"       # lifted from #5D6A80 for legibility
FAINT = "#3A4559"

# geometry
R_CARD = 14
R_TILE = 10
R_CHIP = 5
GRID = 24             # floorplan grid pitch
W = 1000              # design width of full-width artwork
HALF = 490            # design width of paired cards
