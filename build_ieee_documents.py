import os
import sys

# Ensure site-packages are accessible
for p in ['/Library/Frameworks/Python.framework/Versions/3.13/lib/python3.13/site-packages',
          '/Users/tanujsindhu/FoodLensAI/.venv/lib/python3.13/site-packages']:
    if p not in sys.path and os.path.exists(p):
        sys.path.append(p)

import json
import pymupdf
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, FrameBreak, NextPageTemplate, Table, TableStyle, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfgen import canvas

# Register TrueType Times New Roman for ReportLab
FONT_DIR = "/System/Library/Fonts/Supplemental"
pdfmetrics.registerFont(TTFont('Times-Roman', f"{FONT_DIR}/Times New Roman.ttf"))
pdfmetrics.registerFont(TTFont('Times-Bold', f"{FONT_DIR}/Times New Roman Bold.ttf"))
pdfmetrics.registerFont(TTFont('Times-Italic', f"{FONT_DIR}/Times New Roman Italic.ttf"))
pdfmetrics.registerFont(TTFont('Times-BoldItalic', f"{FONT_DIR}/Times New Roman Bold Italic.ttf"))
registerFontFamily('Times-Roman', normal='Times-Roman', bold='Times-Bold', italic='Times-Italic', boldItalic='Times-BoldItalic')

print("Fonts registered successfully.")
