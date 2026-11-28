"""Shared visual tokens for the LifeOS interface.

Keeping colors, spacing and radii in one module keeps every screen visually
consistent and makes the v2 layout tweaks a single-file change.
"""

from __future__ import annotations

# Base surfaces
BG = "#020817"
NAV_BG = "#0B1120"
SURFACE = "#0F172A"
SURFACE_ALT = "#111827"
TRACK = "#1E293B"
BORDER = "#1E293B"

# Text
TEXT = "#F8FAFC"
TEXT_STRONG = "#E5E7EB"
TEXT_SOFT = "#CBD5E1"
TEXT_MUTED = "#94A3B8"
TEXT_FAINT = "#64748B"
ACCENT_SOFT = "#A5F3FC"

# Accents
PURPLE = "#7C3AED"
TEAL = "#14B8A6"
AMBER = "#F59E0B"
GREEN = "#10B981"
GREEN_BRIGHT = "#22C55E"
RED = "#F87171"
YELLOW = "#FACC15"

# Spacing scale
GAP_XS = 4
GAP_SM = 8
GAP = 16
GAP_LG = 24
SECTION_GAP = 20
PAGE_PADDING_X = 28
PAGE_PADDING_Y = 24

# Shape
RADIUS_SM = 10
RADIUS = 16
RADIUS_LG = 18

# Type scale
TITLE_SIZE = 30
SECTION_TITLE_SIZE = 18
METRIC_TITLE_SIZE = 12
METRIC_VALUE_SIZE = 26
