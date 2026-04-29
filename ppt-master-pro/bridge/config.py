# Configuration for PPT Master Pro Bridge Script
import os
from pathlib import Path

# ============ PATHS (EDIT THESE) ============

# Base directory of this skill (auto-detected)
BASE_DIR = Path(__file__).parent.parent

# Path to PPT Master repository (relative or absolute)
PPT_MASTER_PATH = BASE_DIR / ".." / "ppt-master-main"

# Path to UI/UX Pro Max skill (relative or absolute)
UIUX_SKILL_PATH = BASE_DIR / ".." / "ui-ux-pro-max-skill-main"

# ============ ENHANCEMENT BEHAVIOR ============

# Enable/disable automatic UI/UX enhancement
AUTO_ENHANCE = True

# Minimum confidence threshold (0.0-1.0) to apply suggestions
CONFIDENCE_THRESHOLD = 0.7

# ============ PPT-SPECIFIC OVERRIDES ============

# Always ensure font stacks end with PPT-safe fonts
FORCE_PPT_SAFE_FONTS = True

# PPT-safe font fallbacks (in order of preference)
PPT_SAFE_FONTS_CJK = ["Microsoft YaHei", "SimSun", "PingFang SC"]
PPT_SAFE_FONTS_LATIN = ["Arial", "Georgia", "Calibri", "Times New Roman"]
PPT_SAFE_FONTS_MONO = ["Consolas", "Courier New"]

# Maximum number of colors per slide (PPT Master rule)
MAX_COLORS_PER_SLIDE = 4

# Enforce WCAG AA contrast ratio (4.5:1 minimum)
ENFORCE_CONTRAST_RATIO = True

# Filter out styles that don't work in static PPT medium
FILTER_NON_PPT_STYLES = True

# Styles to filter out (interaction/animation-dependent)
BLOCKED_STYLE_KEYWORDS = [
    "parallax",
    "scroll-triggered",
    "hover",
    "micro-interaction",
    "3d hyperrealism",  # PPT rendering limitations
]

# ============ OUTPUT SETTINGS ============

# Default output format: "ppt_lock" (for spec_lock.md) or "human_readable"
DEFAULT_OUTPUT_FORMAT = "ppt_lock"

# Include raw UI/UX output in response (useful for debugging)
INCLUDE_RAW_UIUX_OUTPUT = False

# Log level: DEBUG, INFO, WARNING, ERROR
LOG_LEVEL = "INFO"
