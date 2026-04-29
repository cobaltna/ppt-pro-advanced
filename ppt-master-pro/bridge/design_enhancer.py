#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PPT Master Pro - Design Enhancer Bridge Script

Integrates UI/UX Pro Max's design intelligence into PPT Master's Strategist phase.
Calls UI/UX design system generator and maps output to PPT-compatible spec_lock.md format.

Usage:
    python bridge/design_enhancer.py --query "fintech banking" --uiux-path ../ui-ux-pro-max-skill-main
    python bridge/design_enhancer.py --query "healthcare academic" --output-format human_readable
    python bridge/design_enhancer.py --query "tech startup" --confidence 0.8

Author: PPT Master Pro Integration Layer
License: MIT
"""

import argparse
import csv
import json
import sys
import io
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from config import (
    UIUX_SKILL_PATH,
    CONFIDENCE_THRESHOLD,
    FORCE_PPT_SAFE_FONTS,
    MAX_COLORS_PER_SLIDE,
    ENFORCE_CONTRAST_RATIO,
    FILTER_NON_PPT_STYLES,
    BLOCKED_STYLE_KEYWORDS,
    PPT_SAFE_FONTS_CJK,
    PPT_SAFE_FONTS_LATIN,
    PPT_SAFE_FONTS_MONO,
)

# Force UTF-8 output for Windows compatibility
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
if sys.stderr.encoding and sys.stderr.encoding.lower() != 'utf-8':
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


@dataclass
class ColorToken:
    """Represents a color value with role and rationale."""
    role: str  # bg, primary, accent, etc.
    hex_value: str  # #RRGGBB
    purpose: str  # Human-readable description
    rationale: str  # Why this color was chosen


@dataclass
class TypographyStack:
    """Represents a font stack for a specific role."""
    role: str  # title, body, emphasis, code
    stack: str  # CSS font-family string
    mood: str  # Design mood/description


@dataclass
class StyleRecommendation:
    """Represents a style recommendation with reasoning."""
    recommended_style: str
    anti_patterns: List[str]
    ppt_mapping: str  # How this maps to PPT Master's A/B/C styles
    severity: str  # HIGH, MEDIUM, LOW
    confidence: float  # 0.0-1.0


class DesignEnhancer:
    """
    Main integration class that bridges UI/UX Pro Max and PPT Master.
    
    This class:
    1. Calls UI/UX's design system generator
    2. Filters and adapts recommendations for PPT medium
    3. Outputs in PPT Master's spec_lock.md format
    """

    def __init__(self, uiux_path: Path = None):
        self.uiux_path = Path(uiux_path) if uiux_path else UIUX_SKILL_PATH
        self.uiux_scripts_dir = self.uiux_path / "src" / "ui-ux-pro-max" / "scripts"
        self.uiux_data_dir = self.uiux_path / "src" / "ui-ux-pro-max" / "data"

    def generate_design_system(self, query: str, project_name: str = None) -> Dict[str, Any]:
        """
        Generate complete design system by calling UI/UX engine.
        
        Args:
            query: User's topic/industry keywords (e.g., "fintech banking")
            project_name: Optional project name for design system
            
        Returns:
            Dictionary containing colors, typography, style, and raw UI/UX output
        """
        print(f"🔍 Querying UI/UX design system for: {query}", file=sys.stderr)
        
        try:
            # Import UI/UX's design system generator
            sys.path.insert(0, str(self.uiux_scripts_dir))
            from design_system import DesignSystemGenerator, generate_design_system
            
            # Call the generator (use markdown for structured output)
            raw_output = generate_design_system(
                query=query,
                project_name=project_name or "PPT Project",
                output_format="markdown",
                persist=False
            )
            
            # Parse the structured output (we'll also extract structured data)
            uiux_result = self._parse_uiux_output(raw_output, query)
            
            return uiux_result
            
        except Exception as e:
            print(f"⚠️ Error calling UI/UX engine: {e}", file=sys.stderr)
            print("   Falling back to rule-based matching...", file=sys.stderr)
            return self._fallback_generation(query)

    def _parse_uiux_output(self, raw_output: str, query: str) -> Dict[str, Any]:
        """
        Parse UI/UX design system output into structured format.
        
        Since UI/UX outputs ASCII art + text, we extract key information
        and supplement with direct CSV lookups.
        """
        result = {
            "query": query,
            "raw_output": raw_output,
            "colors": self._extract_colors_from_csv(query),
            "typography": self._extract_typography_from_csv(query),
            "style": self._extract_style_from_reasoning(query),
            "confidence": self._calculate_confidence(query),
        }
        
        return result

    def _extract_colors_from_csv(self, query: str) -> Dict[str, Any]:
        """
        Extract color palette from UI/UX's colors.csv based on industry matching.
        """
        colors_file = self.uiux_data_dir / "colors.csv"
        
        if not colors_file.exists():
            return self._default_colors()
        
        try:
            with open(colors_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            
            # Simple keyword matching
            best_match = None
            best_score = 0
            
            query_lower = query.lower()
            
            for row in rows:
                category = row.get('Category', '').lower()
                style_name = row.get('Style Name', '').lower()
                keywords = row.get('Keywords', '').lower()
                
                # Calculate match score
                score = 0
                if any(kw in query_lower for kw in category.split()):
                    score += 3
                if any(kw in query_lower for kw in style_name.split()):
                    score += 2
                if any(kw in query_lower for kw in keywords.split(',')):
                    score += 1
                
                if score > best_score:
                    best_score = score
                    best_match = row
            
            if best_match and best_score >= 2:
                return {
                    "primary": best_match.get('Primary', '#2563EB'),
                    "secondary": best_match.get('Secondary', '#64748B'),
                    "accent": best_match.get('Accent', '#0EA5E9'),
                    "background": best_match.get('Background', '#FFFFFF'),
                    "text": best_match.get('Text', '#1E293B'),
                    "text_secondary": best_match.get('Text Secondary', '#64748B'),
                    "success": best_match.get('Success', '#10B981'),
                    "warning": best_match.get('Warning', '#F59E0B'),
                    "border": best_match.get('Border', '#E2E8F0'),
                    "category": best_match.get('Category', ''),
                    "style_name": best_match.get('Style Name', ''),
                    "rationale": f"Matched to {best_match.get('Category', 'industry')} palette",
                    "confidence": min(best_score / 5, 1.0),
                }
            
            return self._default_colors()
            
        except Exception as e:
            print(f"   ⚠️ Error reading colors.csv: {e}", file=sys.stderr)
            return self._default_colors()

    def _extract_typography_from_csv(self, query: str) -> Dict[str, Any]:
        """
        Extract typography pairing from UI/UX's typography.csv.
        """
        typo_file = self.uiux_data_dir / "typography.csv"
        
        if not typo_file.exists():
            return self._default_typography()
        
        try:
            with open(typo_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            
            query_lower = query.lower()
            
            # Match by mood/keywords
            best_match = None
            best_score = 0
            
            for row in rows:
                mood = row.get('Mood', '').lower()
                heading_font = row.get('Heading Font', '').lower()
                body_font = row.get('Body Font', '').lower()
                keywords = row.get('Keywords', '').lower()
                
                score = 0
                if any(kw in query_lower for kw in mood.split()):
                    score += 3
                if any(kw in query_lower for kw in keywords.split(',')):
                    score += 2
                # Check for common style keywords
                style_keywords = ['professional', 'modern', 'clean', 'elegant', 'bold']
                for sk in style_keywords:
                    if sk in query_lower and sk in mood:
                        score += 1
                
                if score > best_score:
                    best_score = score
                    best_match = row
            
            if best_match and best_score >= 1:
                result = {
                    "title_family": best_match.get('Heading Font', '"Georgia", serif'),
                    "body_family": best_match.get('Body Font', '"Microsoft YaHei", sans-serif'),
                    "emphasis_family": best_match.get('Accent Font', 'Lora, Georgia, serif'),
                    "code_family": 'Consolas, "Courier New", monospace',
                    "mood": best_match.get('Mood', 'Professional'),
                    "google_fonts_link": best_match.get('Google Fonts Import', ''),
                    "keywords": best_match.get('Keywords', ''),
                    "confidence": min(best_score / 4, 1.0),
                }
                
                # Apply PPT-safe font enforcement
                if FORCE_PPT_SAFE_FONTS:
                    result = self._enforce_ppt_safe_fonts(result)
                
                return result
            
            return self._default_typography()
            
        except Exception as e:
            print(f"   ⚠️ Error reading typography.csv: {e}", file=sys.stderr)
            return self._default_typography()

    def _extract_style_from_reasoning(self, query: str) -> Dict[str, Any]:
        """
        Extract style rules from UI/UX's ui-reasoning.csv (100 industry rules).
        """
        reasoning_file = self.uiux_data_dir / "ui-reasoning.csv"
        
        if not reasoning_file.exists():
            return self._default_style()
        
        try:
            with open(reasoning_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            
            query_lower = query.lower()
            
            # Find best matching industry category
            best_match = None
            best_score = 0
            
            for row in rows:
                category = row.get('UI_Category', '').lower()
                
                # Calculate match score
                score = 0
                category_words = category.replace('/', ' ').replace('-', ' ').split()
                
                for word in category_words:
                    if word in query_lower:
                        score += len(word)  # Longer words = more specific = higher score
                
                if score > best_score:
                    best_score = score
                    best_match = row
            
            if best_match and best_score >= 3:
                # Parse decision rules JSON
                decision_rules = {}
                try:
                    rules_str = best_match.get('Decision_Rules', '{}')
                    decision_rules = json.loads(rules_str)
                except json.JSONDecodeError:
                    pass
                
                # Map UI/UX style to PPT Master's A/B/C system
                recommended_styles = best_match.get('Style_Priority', '')
                ppt_style_mapping = self._map_to_ppt_style(recommended_styles)
                
                result = {
                    "recommended_pattern": best_match.get('Recommended_Pattern', ''),
                    "style_priority": [s.strip() for s in recommended_styles.split('+')],
                    "color_mood": best_match.get('Color_Mood', ''),
                    "typography_mood": best_match.get('Typography_Mood', ''),
                    "key_effects": best_match.get('Key_Effects', ''),
                    "anti_patterns": [p.strip() for p in best_match.get('Anti_Patterns', '').split('+') if p.strip()],
                    "decision_rules": decision_rules,
                    "severity": best_match.get('Severity', 'MEDIUM'),
                    "ppt_style_mapping": ppt_style_mapping,
                    "matched_category": best_match.get('UI_Category', ''),
                    "confidence": min(best_score / 10, 1.0),
                }
                
                # Filter non-PPT styles if enabled
                if FILTER_NON_PPT_STYLES:
                    result['style_priority'] = self._filter_ppt_styles(result['style_priority'])
                
                return result
            
            return self._default_style()
            
        except Exception as e:
            print(f"   ⚠️ Error reading ui-reasoning.csv: {e}", file=sys.stderr)
            return self._default_style()

    def _calculate_confidence(self, query: str) -> float:
        """
        Calculate overall confidence score for the match.
        """
        # This is a simplified version - in production, use weighted average
        # of individual component confidences
        return 0.75  # Default moderate-high confidence

    def _enforce_ppt_safe_fonts(self, typography: Dict[str, Any]) -> Dict[str, Any]:
        """
        Ensure all font stacks end with PPT-safe fallback fonts.
        """
        safe_cjk = ', '.join(f'"{f}"' for f in PPT_SAFE_FONTS_CJK)
        safe_latin = ', '.join(PPT_SAFE_FONTS_LATIN)
        safe_mono = ', '.join(PPT_SAFE_FONTS_MONO)
        
        for role in ['title_family', 'body_family', 'emphasis_family']:
            current = typography.get(role, '')
            # Check if already ends with safe font
            if not any(safe in current for safe in PPT_SAFE_FONTS_LATIN + PPT_SAFE_FONTS_CJK):
                # Append safe fallback
                typography[role] = f'{current}, {safe_latin}' if current else safe_latin
        
        # Code font always gets monospace fallback
        if 'code_family' in typography:
            typography['code_family'] = f'{typography["code_family"]}, {safe_mono}'
        
        return typography

    def _filter_ppt_styles(self, styles: List[str]) -> List[str]:
        """
        Filter out styles that don't work well in static PPT medium.
        """
        filtered = []
        for style in styles:
            style_lower = style.lower().strip()
            is_blocked = any(
                blocked in style_lower 
                for blocked in BLOCKED_STYLE_KEYWORDS
            )
            if not is_blocked:
                filtered.append(style)
            else:
                print(f"   🚫 Filtered out non-PPT style: {style}", file=sys.stderr)
        
        return filtered if filtered else ['Minimalism']  # Fallback to safe default

    def _map_to_ppt_style(self, uiux_styles: str) -> str:
        """
        Map UI/UX style priorities to PPT Master's A/B/C system.
        
        PPT Master styles:
        - A) General Versatile (visual impact first)
        - B) General Consulting (data clarity first)
        - C) Top Consulting (logical persuasion first)
        """
        style_lower = uiux_styles.lower()
        
        # Mapping logic
        if any(word in style_lower for word in ['minimalism', 'flat', 'accessible']):
            return 'B) General Consulting'
        elif any(word in style_lower for word in ['trust', 'authority', 'professional']):
            return 'C) Top Consulting'
        elif any(word in style_lower for word in ['vibrant', 'motion', 'brutalism', 'creative']):
            return 'A) General Versatile'
        else:
            return 'B) General Consulting'  # Safe default

    def _default_colors(self) -> Dict[str, Any]:
        """Return professional default color palette."""
        return {
            "primary": "#2563EB",
            "secondary": "#64748B",
            "accent": "#0EA5E9",
            "background": "#FFFFFF",
            "text": "#1E293B",
            "text_secondary": "#64748B",
            "success": "#10B981",
            "warning": "#F59E0B",
            "border": "#E2E8F0",
            "category": "Default Professional",
            "style_name": "Professional Blue",
            "rationale": "Default professional palette (no specific industry match)",
            "confidence": 0.5,
        }

    def _default_typography(self) -> Dict[str, Any]:
        """Return PPT-safe default typography."""
        return {
            "title_family": f'Georgia, {PPT_SAFE_FONTS_CJK[0]}, serif',
            "body_family": f'{PPT_SAFE_FONTS_CJK[0]}, Arial, sans-serif',
            "emphasis_family": f'Georgia, {PPT_SAFE_FONTS_CJK[1]}, serif',
            "code_family": f'{PPT_SAFE_FONTS_MONO[0]}, {PPT_SAFE_FONTS_MONO[1]}, monospace',
            "mood": "Professional Clean",
            "google_fonts_link": "",
            "keywords": "",
            "confidence": 0.5,
        }

    def _default_style(self) -> Dict[str, Any]:
        """Return default style recommendation."""
        return {
            "recommended_pattern": "Hero + Features + CTA",
            "style_priority": ["Minimalism", "Flat Design"],
            "color_mood": "Professional",
            "typography_mood": "Clean",
            "key_effects": "Subtle transitions",
            "anti_patterns": ["Excessive animation"],
            "decision_rules": {},
            "severity": "MEDIUM",
            "ppt_style_mapping": "B) General Consulting",
            "matched_category": "General",
            "confidence": 0.5,
        }

    def _fallback_generation(self, query: str) -> Dict[str, Any]:
        """
        Fallback method when UI/UX engine is unavailable.
        Uses rule-based matching from CSV files directly.
        """
        print("   📊 Using CSV-based fallback generation", file=sys.stderr)
        
        return {
            "query": query,
            "raw_output": "Fallback mode - using direct CSV lookup",
            "colors": self._extract_colors_from_csv(query),
            "typography": self._extract_typography_from_csv(query),
            "style": self._extract_style_from_reasoning(query),
            "confidence": self._calculate_confidence(query),
        }

    def format_as_spec_lock(self, design_system: Dict[str, Any]) -> str:
        """
        Format the design system as PPT Master's spec_lock.md content.
        
        This is the KEY OUTPUT that gets injected into spec_lock.md
        """
        colors = design_system.get('colors', {})
        typography = design_system.get('typography', {})
        style = design_system.get('style', {})
        
        lines = []
        lines.append("# Execution Lock")
        lines.append("")
        lines.append("> **Generated by PPT Master Pro with UI/UX enhancement**")
        lines.append(f"> Industry: {style.get('matched_category', 'Unknown')} | Confidence: {design_system.get('confidence', 0):.0%}")
        lines.append("")
        
        # Canvas section
        lines.append("## canvas")
        lines.append("- viewBox: 0 0 1280 720")
        lines.append("- format: PPT 16:9")
        lines.append("")
        
        # Colors section (PPT Master format)
        lines.append("## colors")
        color_mappings = [
            ('bg', 'background', 'Page background'),
            ('primary', 'primary', 'Primary color (titles, icons)'),
            ('accent', 'accent', 'Accent color (highlights, links)'),
            ('secondary_accent', 'secondary', 'Secondary emphasis'),
            ('text', 'text', 'Main body text'),
            ('text_secondary', 'text_secondary', 'Captions, annotations'),
            ('border', 'border', 'Card borders, dividers'),
        ]
        
        for lock_role, color_key, purpose in color_mappings:
            hex_val = colors.get(color_key, '#......')
            lines.append(f"- {lock_role}: {hex_val}")
        
        lines.append("")
        
        # Typography section
        lines.append("## typography")
        lines.append(f"- font_family: {typography.get('body_family', '\"Microsoft YaHei\", sans-serif')}")
        
        # Only include different families
        title_fam = typography.get('title_family', '')
        body_fam = typography.get('body_family', '')
        emphasis_fam = typography.get('emphasis_family', '')
        code_fam = typography.get('code_family', '')
        
        if title_fam and title_fam != body_fam:
            lines.append(f"- title_family: {title_fam}")
        if emphasis_fam and emphasis_fam != body_fam:
            lines.append(f"- emphasis_family: {emphasis_fam}")
        if code_fam:
            lines.append(f"- code_family: {code_fam}")
        
        # Default sizes (can be adjusted by Strategist)
        lines.append("- body: 22")
        lines.append("- title: 32")
        lines.append("- subtitle: 24")
        lines.append("- annotation: 14")
        lines.append("")
        
        # Icons section (placeholder - will be filled by Strategist)
        lines.append("## icons")
        lines.append("- library: chunk-filled")
        lines.append("- inventory: [to be determined]")
        lines.append("")
        
        # Images section (placeholder)
        lines.append("## images")
        lines.append("- [to be determined]")
        lines.append("")
        
        # Page rhythm (placeholder)
        lines.append("## page_rhythm")
        lines.append("- [to be determined]")
        lines.append("")
        
        # Forbidden items (enhanced with UI/UX anti-patterns)
        lines.append("## forbidden")
        lines.append("- Mixing icon libraries")
        forbidden_items = [
            "rgba()",
            "<style>, class, <foreignObject>, textPath, @font-face, <animate*>, <script>",
            "<g opacity> (set opacity on each child element individually)",
            "HTML named entities in text",
        ]
        
        # Add UI/UX anti-patterns
        anti_patterns = style.get('anti_patterns', [])
        for pattern in anti_patterns[:3]:  # Top 3 anti-patterns
            clean_pattern = pattern.strip().capitalize()
            if clean_pattern:
                forbidden_items.append(f"UI/UX Anti-Pattern: {clean_pattern}")
        
        for item in forbidden_items:
            lines.append(f"- {item}")
        
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append("## 🎨 Design Rationale (from UI/UX Pro Max)")
        lines.append(f"- **Color Palette**: {colors.get('style_name', 'Professional')} ({colors.get('category', 'Default')})")
        lines.append(f"- **Color Rationale**: {colors.get('rationale', 'Industry-standard selection')}")
        lines.append(f"- **Typography Mood**: {typography.get('mood', 'Professional Clean')}")
        lines.append(f"- **Recommended Style**: {', '.join(style.get('style_priority', []))}")
        lines.append(f"- **Anti-Patterns Avoided**: {', '.join(anti_patterns[:5])}")
        lines.append(f"- **Severity**: {style.get('severity', 'MEDIUM')}")
        
        return '\n'.join(lines)

    def format_as_human_readable(self, design_system: Dict[str, Any]) -> str:
        """
        Format the design system as human-readable narrative for design_spec.md.
        """
        colors = design_system.get('colors', {})
        typography = design_system.get('typography', {})
        style = design_system.get('style', {})
        
        lines = []
        lines.append("# 🎨 Enhanced Design Specification (UI/UX Powered)")
        lines.append("")
        lines.append(f"> **Auto-generated by PPT Master Pro** | Query: `{design_system.get('query', '')}`")
        lines.append(f"> **Matched Industry**: {style.get('matched_category', 'General')} | Confidence: {design_system.get('confidence', 0):.0%}")
        lines.append("")
        
        # Color Scheme Section
        lines.append("## III. Visual Theme - Enhanced Color Scheme")
        lines.append("")
        lines.append("### Theme Style")
        lines.append(f"- **Style**: {', '.join(style.get('style_priority', ['Minimalism']))}")
        lines.append(f"- **Tone**: {typography.get('mood', 'Professional')}")
        lines.append(f"- **Pattern**: {style.get('recommended_pattern', 'Standard')}")
        lines.append("")
        
        lines.append("### Color Scheme (Industry-Optimized)")
        lines.append("")
        lines.append("| Role | HEX | Purpose | Source |")
        lines.append("| ---- | --- | ------- | ------ |")
        
        color_table = [
            ('Background', colors.get('background', '#FFFFFF'), 'Page background', colors.get('category', '')),
            ('Primary', colors.get('primary', '#2563EB'), 'Titles, key sections', 'UI/UX Palette'),
            ('Accent', colors.get('accent', '#0EA5E9'), 'Data highlights, links', 'UI/UX Palette'),
            ('Secondary', colors.get('secondary', '#64748B'), 'Secondary emphasis', 'UI/UX Palette'),
            ('Body Text', colors.get('text', '#1E293B'), 'Main content', 'Accessibility'),
            ('Secondary Text', colors.get('text_secondary', '#64748B'), 'Captions', 'Accessibility'),
            ('Border', colors.get('border', '#E2E8F0'), 'Dividers', 'UI/UX Palette'),
        ]
        
        for role, hex_val, purpose, source in color_table:
            lines.append(f"| **{role}** | `{hex_val}` | {purpose} | {source} |")
        
        lines.append("")
        lines.append(f"**Rationale**: {colors.get('rationale', 'Professional industry-standard palette')}")
        lines.append("")
        
        # Typography Section
        lines.append("## IV. Typography System - Expert Pairing")
        lines.append("")
        lines.append(f"**Typography Direction**: {typography.get('mood', 'Professional Clean')}")
        lines.append("")
        lines.append("| Role | Font Stack | Mood |")
        lines.append("| ---- | ---------- | ----- |")
        lines.append(f"| **Title** | {typography.get('title_family', 'Georgia, serif')} | Elegant, authoritative |")
        lines.append(f"| **Body** | {typography.get('body_family', 'Microsoft YaHei, sans-serif')} | Clean, readable |")
        lines.append(f"| **Emphasis** | {typography.get('emphasis_family', 'Georgia, serif')} | Distinctive |")
        lines.append(f"| **Code** | {typography.get('code_family', 'Consolas, monospace')} | Technical |")
        lines.append("")
        
        if typography.get('google_fonts_link'):
            lines.append(f"**Google Fonts**: {typography['google_fonts_link']}")
            lines.append("")
        
        # Style Rules Section
        lines.append("## V. Style Guidelines - Professional Rules")
        lines.append("")
        lines.append("### ✅ Recommended Approaches")
        for rec in style.get('style_priority', [])[:5]:
            lines.append(f"- ✅ {rec}")
        lines.append("")
        
        lines.append("### ❌ Anti-Patterns to Avoid")
        for pattern in style.get('anti_patterns', [])[:5]:
            lines.append(f"- ❌ {pattern}")
        lines.append("")
        
        if style.get('decision_rules'):
            lines.append("### 🎯 Decision Rules")
            for condition, action in style.get('decision_rules', {}).items():
                lines.append(f"- **If {condition}**: {action}")
            lines.append("")
        
        lines.append(f"**Rule Severity**: {style.get('severity', 'MEDIUM')}")
        lines.append("**Source**: UI/UX Pro Max Reasoning Engine (100 industry rules)")
        
        return '\n'.join(lines)


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="PPT Master Pro - Design Enhancer Bridge",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python design_enhancer.py --query "fintech banking"
  python design_enhancer.py --query "healthcare academic" --output-format human_readable
  python design_enhancer.py --query "tech startup" --uiux-path /path/to/ui-ux-pro-max-skill
        """
    )
    
    parser.add_argument(
        "--query", "-q",
        required=True,
        help="Topic/industry keywords (e.g., 'fintech banking', 'healthcare medical')"
    )
    
    parser.add_argument(
        "--uiux-path", "-u",
        type=Path,
        default=None,
        help="Path to ui-ux-pro-max-skill directory (optional, uses config.py default)"
    )
    
    parser.add_argument(
        "--output-format", "-f",
        choices=["ppt_lock", "human_readable", "json"],
        default="ppt_lock",
        help="Output format (default: ppt_lock for spec_lock.md)"
    )
    
    parser.add_argument(
        "--project-name", "-p",
        type=str,
        default=None,
        help="Project name for design system"
    )
    
    parser.add_argument(
        "--confidence", "-c",
        type=float,
        default=None,
        help="Override minimum confidence threshold (0.0-1.0)"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output (show raw UI/UX output)"
    )
    
    args = parser.parse_args()
    
    # Create enhancer instance
    enhancer = DesignEnhancer(uiux_path=args.uiux_path)
    
    # Generate design system
    design_system = enhancer.generate_design_system(
        query=args.query,
        project_name=args.project_name
    )
    
    # Check confidence threshold
    confidence_threshold = args.confidence or CONFIDENCE_THRESHOLD
    actual_confidence = design_system.get('confidence', 0)
    
    if actual_confidence < confidence_threshold:
        print(f"\n⚠️ Low confidence match ({actual_confidence:.0%} < {confidence_threshold:.0%})", file=sys.stderr)
        print("   Using enhanced defaults with partial UI/UX suggestions.", file=sys.stderr)
    
    # Format output
    if args.output_format == "ppt_lock":
        output = enhancer.format_as_spec_lock(design_system)
    elif args.output_format == "human_readable":
        output = enhancer.format_as_human_readable(design_system)
    elif args.output_format == "json":
        output = json.dumps(design_system, indent=2, ensure_ascii=False, default=str)
    else:
        output = enhancer.format_as_spec_lock(design_system)
    
    # Print result
    print(output)
    
    # Verbose mode: show raw UI/UX output
    if args.verbose and design_system.get('raw_output'):
        print("\n" + "=" * 60, file=sys.stderr)
        print("📋 RAW UI/UX OUTPUT:", file=sys.stderr)
        print("=" * 60, file=sys.stderr)
        print(design_system['raw_output'], file=sys.stderr)
    
    # Exit with warning code if low confidence
    if actual_confidence < confidence_threshold:
        sys.exit(2)  # Special exit code for low confidence
    
    sys.exit(0)


if __name__ == "__main__":
    main()
