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
from docx.enum.table import WD_TABLE_ALIGNMENT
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

# Register TrueType Times New Roman
FONT_DIR = "/System/Library/Fonts/Supplemental"
pdfmetrics.registerFont(TTFont('Times-Roman', f"{FONT_DIR}/Times New Roman.ttf"))
pdfmetrics.registerFont(TTFont('Times-Bold', f"{FONT_DIR}/Times New Roman Bold.ttf"))
pdfmetrics.registerFont(TTFont('Times-Italic', f"{FONT_DIR}/Times New Roman Italic.ttf"))
pdfmetrics.registerFont(TTFont('Times-BoldItalic', f"{FONT_DIR}/Times New Roman Bold Italic.ttf"))
registerFontFamily('Times-Roman', normal='Times-Roman', bold='Times-Bold', italic='Times-Italic', boldItalic='Times-BoldItalic')

# --- DATA FOR THE FIVE TABLES ---
TBL1_DATA = [
    ['Tier', 'Main Components'],
    ['1. Presentation', 'Responsive UI, drag-and-drop uploader, client-side type/size checks (≤15 MB), top-3 confidence bars, nutrition display'],
    ['2. Service', 'FastAPI REST endpoints (/health, /predict), CORS middleware, Pydantic schema validation, in-memory stream decoder'],
    ['3. Inference', 'Preprocessing layer ([-1, 1] scaling), frozen MobileNetV2 backbone, Global Average Pooling and Dropout, 30-class Softmax head, nutritional knowledge engine']
]

TBL2_HEADER = ['ID', 'Class', 'Total', 'Train', 'Val', 'Test', 'ID', 'Class', 'Total', 'Train', 'Val', 'Test']
TBL2_ROWS = [
    ['0', 'Aloo Gobi', '200', '160', '20', '20', '15', 'Fish Curry', '200', '160', '20', '20'],
    ['1', 'Aloo Masala', '200', '160', '20', '20', '16', 'Fried Rice', '354', '283', '36', '35'],
    ['2', 'Bhindi Masala', '400', '320', '40', '40', '17', 'Ghevar', '200', '160', '20', '20'],
    ['3', 'Biryani', '400', '320', '40', '40', '18', 'Green Chutney', '200', '160', '20', '20'],
    ['4', 'Burger', '307', '246', '31', '30', '19', 'Gulab Jamun', '288', '230', '29', '29'],
    ['5', 'Butter Naan', '326', '261', '33', '32', '20', 'Idli', '673', '538', '67', '68'],
    ['6', 'Chai', '581', '465', '58', '58', '21', 'Jalebi', '693', '554', '69', '70'],
    ['7', 'Chapati', '609', '487', '61', '61', '22', 'Kaathi Rolls', '285', '228', '29', '28'],
    ['8', 'Chicken Curry', '200', '160', '20', '20', '23', 'Kadai Paneer', '410', '328', '41', '41'],
    ['9', 'Chole', '400', '320', '40', '40', '24', 'Kebab', '200', '160', '20', '20'],
    ['10', 'Chole Bhature', '806', '645', '80', '81', '25', 'Kheer', '200', '160', '20', '20'],
    ['11', 'Coconut Chutney', '200', '160', '20', '20', '26', 'Kulfi', '423', '338', '43', '42'],
    ['12', 'Dal Makhani', '713', '570', '71', '72', '27', 'Lassi', '200', '160', '20', '20'],
    ['13', 'Dhokla', '487', '390', '48', '49', '28', 'Masala Dosa', '505', '404', '50', '51'],
    ['14', 'Dum Aloo', '200', '160', '20', '20', '29', 'Modak', '172', '138', '17', '17']
]

TBL3_DATA = [
    ['Parameter', 'Specification / Value'],
    ['Backbone', 'MobileNetV2 (inverted residuals, linear bottlenecks), pretrained on ImageNet-1K'],
    ['Input', '224×224 pixels, 3 channels (RGB)'],
    ['Preprocessing', 'Lambda(preprocess_input), [0, 255] to [-1, 1]'],
    ['Frozen weights', '154 layers (2,257,984 non-trainable parameters)'],
    ['Head', 'GlobalAveragePooling2D + Dropout (0.3) + Dense(30, Softmax); 38,430 trainable parameters'],
    ['Total parameters', '2,296,414 (8.76 MB)'],
    ['Batch size / epochs', '16 / max 15'],
    ['Winning checkpoint', 'Epoch 12 (val loss 0.6746, val accuracy 80.33%)'],
    ['Optimizer', 'Adam (LR 0.001, β1 0.9, β2 0.999)'],
    ['LR scheduler', 'ReduceLROnPlateau (factor 0.2, patience 2, min LR 1e-6)'],
    ['Loss', 'Sparse Categorical Cross-Entropy, balanced class weights'],
    ['Augmentation', 'RandomFlip (horizontal), RandomRotation (0.1), RandomZoom (0.1); training only']
]

TBL4_HEADER = ['ID', 'Class', 'Prec.', 'Rec.', 'F1', 'ID', 'Class', 'Prec.', 'Rec.', 'F1']
TBL4_ROWS = [
    ['0', 'Aloo Gobi', '0.7368', '0.7000', '0.7179', '15', 'Fish Curry', '0.6667', '0.5000', '0.5714'],
    ['1', 'Aloo Masala', '0.7273', '0.8000', '0.7619', '16', 'Fried Rice', '0.7857', '0.9429', '0.8571'],
    ['2', 'Bhindi Masala', '1.0000', '0.6250', '0.7692', '17', 'Ghevar', '0.8000', '0.8000', '0.8000'],
    ['3', 'Biryani', '0.8810', '0.9250', '0.9024', '18', 'Green Chutney', '0.9091', '1.0000', '0.9524'],
    ['4', 'Burger', '0.8571', '1.0000', '0.9231', '19', 'Gulab Jamun', '0.9667', '1.0000', '0.9831'],
    ['5', 'Butter Naan', '0.7027', '0.8125', '0.7536', '20', 'Idli', '1.0000', '0.8088', '0.8943'],
    ['6', 'Chai', '0.8571', '0.9310', '0.8926', '21', 'Jalebi', '0.9701', '0.9286', '0.9489'],
    ['7', 'Chapati', '0.8571', '0.5902', '0.6990', '22', 'Kaathi Rolls', '0.5854', '0.8571', '0.6957'],
    ['8', 'Chicken Curry', '0.5000', '0.2000', '0.2857', '23', 'Kadai Paneer', '0.4205', '0.9024', '0.5736'],
    ['9', 'Chole', '0.8056', '0.7250', '0.7632', '24', 'Kebab', '0.9375', '0.7500', '0.8333'],
    ['10', 'Chole Bhature', '0.9459', '0.8642', '0.9032', '25', 'Kheer', '0.9048', '0.9500', '0.9268'],
    ['11', 'Coconut Chutney', '0.6800', '0.8500', '0.7556', '26', 'Kulfi', '0.7561', '0.7381', '0.7470'],
    ['12', 'Dal Makhani', '0.8281', '0.7361', '0.7794', '27', 'Lassi', '0.9375', '0.7500', '0.8333'],
    ['13', 'Dhokla', '0.7593', '0.8367', '0.7961', '28', 'Masala Dosa', '0.8478', '0.7647', '0.8041'],
    ['14', 'Dum Aloo', '0.7368', '0.7000', '0.7179', '29', 'Modak', '0.8947', '1.0000', '0.9444']
]

TBL5_DATA = [
    ['Dish', 'Serving', 'Energy', 'Prot.', 'Carb.', 'Fat'],
    ['Aloo Gobi', '1 cup (150 g)', '150 kcal', '4.0 g', '22.0 g', '6.0 g'],
    ['Aloo Masala', '1 cup (150 g)', '180 kcal', '3.5 g', '26.0 g', '7.5 g'],
    ['Bhindi Masala', '1 cup (140 g)', '120 kcal', '3.0 g', '14.0 g', '6.0 g'],
    ['Biryani', '1 plate (250 g)', '380 kcal', '12.0 g', '52.0 g', '14.0 g'],
    ['Burger', '1 piece (180 g)', '320 kcal', '11.0 g', '38.0 g', '15.0 g'],
    ['Butter Naan', '1 piece (90 g)', '260 kcal', '6.0 g', '42.0 g', '8.0 g'],
    ['Chai', '1 cup (150 ml)', '95 kcal', '3.0 g', '12.0 g', '3.5 g'],
    ['Chapati', '1 piece (40 g)', '105 kcal', '3.5 g', '21.0 g', '0.8 g'],
    ['Chicken Curry', '1 cup (200 g)', '290 kcal', '24.0 g', '8.0 g', '18.0 g'],
    ['Chole', '1 cup (180 g)', '240 kcal', '11.0 g', '35.0 g', '7.0 g'],
    ['Chole Bhature', '2 pcs + chole', '580 kcal', '15.0 g', '72.0 g', '26.0 g'],
    ['Coconut Chutney', '2 tbsp (40 g)', '90 kcal', '1.2 g', '3.5 g', '8.0 g'],
    ['Dal Makhani', '1 cup (200 g)', '310 kcal', '12.0 g', '34.0 g', '14.0 g'],
    ['Dhokla', '2 pcs (100 g)', '160 kcal', '6.0 g', '26.0 g', '3.5 g'],
    ['Dum Aloo', '1 cup (180 g)', '230 kcal', '4.0 g', '28.0 g', '12.0 g'],
    ['Fish Curry', '1 cup (200 g)', '240 kcal', '22.0 g', '6.0 g', '14.0 g'],
    ['Fried Rice', '1 plate (220 g)', '310 kcal', '6.0 g', '54.0 g', '8.5 g'],
    ['Ghevar', '1 piece (100 g)', '420 kcal', '4.5 g', '58.0 g', '19.0 g'],
    ['Green Chutney', '2 tbsp (35 g)', '25 kcal', '1.0 g', '4.0 g', '0.5 g'],
    ['Gulab Jamun', '2 pcs (80 g)', '300 kcal', '4.0 g', '48.0 g', '11.0 g'],
    ['Idli', '2 pcs (100 g)', '130 kcal', '4.5 g', '27.0 g', '0.6 g'],
    ['Jalebi', '3 pcs (75 g)', '310 kcal', '2.0 g', '64.0 g', '6.0 g'],
    ['Kaathi Rolls', '1 roll (160 g)', '340 kcal', '13.0 g', '40.0 g', '14.0 g'],
    ['Kadai Paneer', '1 cup (200 g)', '350 kcal', '16.0 g', '12.0 g', '27.0 g'],
    ['Kebab', '2 pcs (90 g)', '210 kcal', '17.0 g', '6.0 g', '13.0 g'],
    ['Kheer', '1 bowl (150 g)', '220 kcal', '5.5 g', '32.0 g', '8.0 g'],
    ['Kulfi', '1 bar (80 g)', '190 kcal', '4.0 g', '22.0 g', '10.0 g'],
    ['Lassi', '1 glass (250 ml)', '210 kcal', '7.0 g', '28.0 g', '8.0 g'],
    ['Masala Dosa', '1 dosa (180 g)', '290 kcal', '6.0 g', '46.0 g', '9.5 g'],
    ['Modak', '2 pcs (80 g)', '240 kcal', '3.0 g', '44.0 g', '6.5 g']
]

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.saveState()
        self.setFont('Times-Roman', 10)
        self.drawCentredString(306, 36, str(self._pageNumber))
        self.restoreState()

# XML formatting helpers for DOCX
def set_cell_margins(cell, top=30, bottom=30, left=40, right=40):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)

def set_cell_shading(cell, color_hex="F2F2F2"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    tcPr.append(shd)

def set_ieee_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        f'<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
        f'<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="D3D3D3"/>'
        f'<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def set_section_columns(section, num_cols=2, space_dxa=360):
    sectPr = section._sectPr
    cols = sectPr.xpath('./w:cols')
    if cols:
        cols[0].set(qn('w:num'), str(num_cols))
        cols[0].set(qn('w:space'), str(space_dxa))
    else:
        new_cols = parse_xml(f'<w:cols {nsdecls("w")} w:num="{num_cols}" w:space="{space_dxa}"/>')
        sectPr.append(new_cols)

print("Setup completed.")
