"""
FoodLens IEEE Final – complete generator
Produces: FoodLens_IEEE_Final.pdf  +  FoodLens_IEEE_Final.docx
Strategy:
  1. Re-flow all original text from FoodLens.pdf verbatim (no edits).
  2. Insert all five tables at their correct contextual positions.
  3. Maintain IEEE two-column letter layout, Times New Roman fonts.
"""
import os, sys

for p in [
    '/Library/Frameworks/Python.framework/Versions/3.13/lib/python3.13/site-packages',
    '/Users/tanujsindhu/FoodLensAI/.venv/lib/python3.13/site-packages',
]:
    if p not in sys.path and os.path.exists(p):
        sys.path.insert(0, p)

# ── imports ──────────────────────────────────────────────────────────────────
import pymupdf                                   # PDF reading
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn

from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame,
    Paragraph, Spacer, FrameBreak, NextPageTemplate,
    Table, TableStyle, KeepTogether,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfgen import canvas as rl_canvas

# ── fonts ─────────────────────────────────────────────────────────────────────
FD = "/System/Library/Fonts/Supplemental"
pdfmetrics.registerFont(TTFont('TNR',   f"{FD}/Times New Roman.ttf"))
pdfmetrics.registerFont(TTFont('TNR-B', f"{FD}/Times New Roman Bold.ttf"))
pdfmetrics.registerFont(TTFont('TNR-I', f"{FD}/Times New Roman Italic.ttf"))
pdfmetrics.registerFont(TTFont('TNR-BI',f"{FD}/Times New Roman Bold Italic.ttf"))
registerFontFamily('TNR', normal='TNR', bold='TNR-B', italic='TNR-I', boldItalic='TNR-BI')

# ── page geometry (Letter, IEEE single-column header + two body columns) ──────
PW, PH   = letter                # 612 × 792 pt
LM, RM   = 45.1, 42.3           # left / right margin  (612-45.1-42.3 = 524.6 usable)
TM, BM   = 54.0, 54.0           # top / bottom margin
COL_W    = 254.6                 # each column width
COL_GAP  = 15.4                  # gutter between columns
BODY_TOP = TM
BODY_H   = PH - TM - BM         # 684 pt

# ── table data ────────────────────────────────────────────────────────────────
TBL1_DATA = [
    ['Tier', 'Main Components'],
    ['1. Presentation',
     'Responsive UI, drag-and-drop uploader, client-side type/size checks\n'
     '(\u226415\u00a0MB), top-3 confidence bars, nutrition display'],
    ['2. Service',
     'FastAPI REST endpoints (/health,\u00a0/predict), CORS middleware,\n'
     'Pydantic schema validation, in-memory stream decoder'],
    ['3. Inference',
     'Preprocessing layer ([\u22121,\u00a01] scaling), frozen MobileNetV2 backbone,\n'
     'Global Average Pooling and Dropout, 30-class Softmax head,\n'
     'nutritional knowledge engine'],
]

TBL2_HEADER = ['ID','Class','Total','Train','Val','Test',
               'ID','Class','Total','Train','Val','Test']
TBL2_ROWS = [
    ['0','Aloo Gobi',      '200','160','20','20', '15','Fish Curry',      '200','160','20','20'],
    ['1','Aloo Masala',    '200','160','20','20', '16','Fried Rice',       '354','283','36','35'],
    ['2','Bhindi Masala',  '400','320','40','40', '17','Ghevar',           '200','160','20','20'],
    ['3','Biryani',        '400','320','40','40', '18','Green Chutney',    '200','160','20','20'],
    ['4','Burger',         '307','246','31','30', '19','Gulab Jamun',      '288','230','29','29'],
    ['5','Butter Naan',    '326','261','33','32', '20','Idli',             '673','538','67','68'],
    ['6','Chai',           '581','465','58','58', '21','Jalebi',           '693','554','69','70'],
    ['7','Chapati',        '609','487','61','61', '22','Kaathi Rolls',     '285','228','29','28'],
    ['8','Chicken Curry',  '200','160','20','20', '23','Kadai Paneer',     '410','328','41','41'],
    ['9','Chole',          '400','320','40','40', '24','Kebab',            '200','160','20','20'],
    ['10','Chole Bhature', '806','645','80','81', '25','Kheer',            '200','160','20','20'],
    ['11','Coconut Chutney','200','160','20','20','26','Kulfi',            '423','338','43','42'],
    ['12','Dal Makhani',   '713','570','71','72', '27','Lassi',            '200','160','20','20'],
    ['13','Dhokla',        '487','390','48','49', '28','Masala Dosa',      '505','404','50','51'],
    ['14','Dum Aloo',      '200','160','20','20', '29','Modak',            '172','138','17','17'],
]

TBL3_DATA = [
    ['Parameter', 'Specification / Value'],
    ['Backbone',          'MobileNetV2 (inverted residuals, linear bottlenecks),\npretrained on ImageNet-1K'],
    ['Input',             '224\u00d7224 pixels, 3 channels (RGB)'],
    ['Preprocessing',     'Lambda(preprocess_input), [0,\u00a0255] to [\u22121,\u00a01]'],
    ['Frozen weights',    '154 layers (2,257,984 non-trainable parameters)'],
    ['Head',              'GlobalAveragePooling2D + Dropout (0.3) + Dense(30, Softmax);\n38,430 trainable parameters'],
    ['Total parameters',  '2,296,414 (8.76\u00a0MB)'],
    ['Batch size / epochs','16 / max 15'],
    ['Winning checkpoint','Epoch 12 (val loss 0.6746, val accuracy 80.33%)'],
    ['Optimizer',         'Adam (LR\u00a00.001, \u03b21\u00a00.9, \u03b22\u00a00.999)'],
    ['LR scheduler',      'ReduceLROnPlateau (factor 0.2, patience 2, min LR 1e-6)'],
    ['Loss',              'Sparse Categorical Cross-Entropy, balanced class weights'],
    ['Augmentation',      'RandomFlip (horizontal), RandomRotation (0.1), RandomZoom (0.1); training only'],
]

TBL4_HEADER = ['ID','Class','Prec.','Rec.','F1',
               'ID','Class','Prec.','Rec.','F1']
TBL4_ROWS = [
    ['0','Aloo Gobi',      '0.7368','0.7000','0.7179','15','Fish Curry',    '0.6667','0.5000','0.5714'],
    ['1','Aloo Masala',    '0.7273','0.8000','0.7619','16','Fried Rice',    '0.7857','0.9429','0.8571'],
    ['2','Bhindi Masala',  '1.0000','0.6250','0.7692','17','Ghevar',        '0.8000','0.8000','0.8000'],
    ['3','Biryani',        '0.8810','0.9250','0.9024','18','Green Chutney', '0.9091','1.0000','0.9524'],
    ['4','Burger',         '0.8571','1.0000','0.9231','19','Gulab Jamun',   '0.9667','1.0000','0.9831'],
    ['5','Butter Naan',    '0.7027','0.8125','0.7536','20','Idli',          '1.0000','0.8088','0.8943'],
    ['6','Chai',           '0.8571','0.9310','0.8926','21','Jalebi',        '0.9701','0.9286','0.9489'],
    ['7','Chapati',        '0.8571','0.5902','0.6990','22','Kaathi Rolls',  '0.5854','0.8571','0.6957'],
    ['8','Chicken Curry',  '0.5000','0.2000','0.2857','23','Kadai Paneer',  '0.4205','0.9024','0.5736'],
    ['9','Chole',          '0.8056','0.7250','0.7632','24','Kebab',         '0.9375','0.7500','0.8333'],
    ['10','Chole Bhature', '0.9459','0.8642','0.9032','25','Kheer',         '0.9048','0.9500','0.9268'],
    ['11','Coconut Chutney','0.6800','0.8500','0.7556','26','Kulfi',        '0.7561','0.7381','0.7470'],
    ['12','Dal Makhani',   '0.8281','0.7361','0.7794','27','Lassi',         '0.9375','0.7500','0.8333'],
    ['13','Dhokla',        '0.7593','0.8367','0.7961','28','Masala Dosa',   '0.8478','0.7647','0.8041'],
    ['14','Dum Aloo',      '0.7368','0.7000','0.7179','29','Modak',         '0.8947','1.0000','0.9444'],
]

TBL5_DATA = [
    ['Dish','Serving','Energy','Prot.','Carb.','Fat'],
    ['Aloo Gobi',      '1 cup (150 g)', '150 kcal','4.0 g','22.0 g','6.0 g'],
    ['Aloo Masala',    '1 cup (150 g)', '180 kcal','3.5 g','26.0 g','7.5 g'],
    ['Bhindi Masala',  '1 cup (140 g)', '120 kcal','3.0 g','14.0 g','6.0 g'],
    ['Biryani',        '1 plate (250 g)','380 kcal','12.0 g','52.0 g','14.0 g'],
    ['Burger',         '1 piece (180 g)','320 kcal','11.0 g','38.0 g','15.0 g'],
    ['Butter Naan',    '1 piece (90 g)', '260 kcal','6.0 g','42.0 g','8.0 g'],
    ['Chai',           '1 cup (150 ml)', '95 kcal', '3.0 g','12.0 g','3.5 g'],
    ['Chapati',        '1 piece (40 g)', '105 kcal','3.5 g','21.0 g','0.8 g'],
    ['Chicken Curry',  '1 cup (200 g)', '290 kcal','24.0 g','8.0 g','18.0 g'],
    ['Chole',          '1 cup (180 g)', '240 kcal','11.0 g','35.0 g','7.0 g'],
    ['Chole Bhature',  '2 pcs + chole', '580 kcal','15.0 g','72.0 g','26.0 g'],
    ['Coconut Chutney','2 tbsp (40 g)', '90 kcal', '1.2 g','3.5 g','8.0 g'],
    ['Dal Makhani',    '1 cup (200 g)', '310 kcal','12.0 g','34.0 g','14.0 g'],
    ['Dhokla',         '2 pcs (100 g)', '160 kcal','6.0 g','26.0 g','3.5 g'],
    ['Dum Aloo',       '1 cup (180 g)', '230 kcal','4.0 g','28.0 g','12.0 g'],
    ['Fish Curry',     '1 cup (200 g)', '240 kcal','22.0 g','6.0 g','14.0 g'],
    ['Fried Rice',     '1 plate (220 g)','310 kcal','6.0 g','54.0 g','8.5 g'],
    ['Ghevar',         '1 piece (100 g)','420 kcal','4.5 g','58.0 g','19.0 g'],
    ['Green Chutney',  '2 tbsp (35 g)', '25 kcal', '1.0 g','4.0 g','0.5 g'],
    ['Gulab Jamun',    '2 pcs (80 g)',  '300 kcal','4.0 g','48.0 g','11.0 g'],
    ['Idli',           '2 pcs (100 g)', '130 kcal','4.5 g','27.0 g','0.6 g'],
    ['Jalebi',         '3 pcs (75 g)',  '310 kcal','2.0 g','64.0 g','6.0 g'],
    ['Kaathi Rolls',   '1 roll (160 g)','340 kcal','13.0 g','40.0 g','14.0 g'],
    ['Kadai Paneer',   '1 cup (200 g)', '350 kcal','16.0 g','12.0 g','27.0 g'],
    ['Kebab',          '2 pcs (90 g)',  '210 kcal','17.0 g','6.0 g','13.0 g'],
    ['Kheer',          '1 bowl (150 g)','220 kcal','5.5 g','32.0 g','8.0 g'],
    ['Kulfi',          '1 bar (80 g)',  '190 kcal','4.0 g','22.0 g','10.0 g'],
    ['Lassi',          '1 glass (250 ml)','210 kcal','7.0 g','28.0 g','8.0 g'],
    ['Masala Dosa',    '1 dosa (180 g)','290 kcal','6.0 g','46.0 g','9.5 g'],
    ['Modak',          '2 pcs (80 g)',  '240 kcal','3.0 g','44.0 g','6.5 g'],
]

# ═════════════════════════════════════════════════════════════════════════════
# SECTION A – PDF GENERATION
# ═════════════════════════════════════════════════════════════════════════════

class NumberedCanvas(rl_canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_page_number()
            rl_canvas.Canvas.showPage(self)
        rl_canvas.Canvas.save(self)

    def _draw_page_number(self):
        self.saveState()
        self.setFont('TNR', 10)
        self.drawCentredString(PW / 2, 36, str(self._pageNumber))
        self.restoreState()


def make_styles():
    ss = getSampleStyleSheet()
    base = dict(fontName='TNR', fontSize=9, leading=11,
                spaceAfter=4, alignment=4)   # 4 = JUSTIFY

    styles = {}
    styles['body'] = ParagraphStyle('body', **base)
    styles['body_indent'] = ParagraphStyle('body_indent', firstLineIndent=14, **base)
    styles['h1'] = ParagraphStyle('h1', fontName='TNR-B', fontSize=9, leading=12,
                                  spaceBefore=6, spaceAfter=4,
                                  alignment=1)                # centered
    styles['h2'] = ParagraphStyle('h2', fontName='TNR-BI', fontSize=9, leading=11,
                                  spaceBefore=5, spaceAfter=3,
                                  alignment=0)
    styles['h3'] = ParagraphStyle('h3', fontName='TNR-BI', fontSize=8.5, leading=11,
                                  spaceBefore=4, spaceAfter=2,
                                  alignment=0)
    styles['title'] = ParagraphStyle('title', fontName='TNR-B', fontSize=18,
                                     leading=22, spaceAfter=6, alignment=1)
    styles['author'] = ParagraphStyle('author', fontName='TNR', fontSize=9,
                                      leading=11, spaceAfter=2, alignment=1)
    styles['abstract_label'] = ParagraphStyle('abstract_label', fontName='TNR-B',
                                               fontSize=9, leading=11,
                                               spaceAfter=0, alignment=1)
    styles['caption'] = ParagraphStyle('caption', fontName='TNR-B', fontSize=8,
                                       leading=10, spaceAfter=4, alignment=1)
    styles['ref'] = ParagraphStyle('ref', fontName='TNR', fontSize=8, leading=10,
                                   spaceAfter=2, leftIndent=16, firstLineIndent=-16,
                                   alignment=4)
    return styles


def ieee_table_style(has_header=True, small=False):
    fs = 7 if small else 8
    cmds = [
        ('FONTNAME',    (0,0), (-1,-1), 'TNR'),
        ('FONTSIZE',    (0,0), (-1,-1), fs),
        ('LEADING',     (0,0), (-1,-1), fs + 2),
        ('TOPPADDING',  (0,0), (-1,-1), 2),
        ('BOTTOMPADDING',(0,0),(-1,-1), 2),
        ('LEFTPADDING', (0,0), (-1,-1), 3),
        ('RIGHTPADDING',(0,0), (-1,-1), 3),
        ('ALIGN',       (0,0), (-1,-1), 'LEFT'),
        ('VALIGN',      (0,0), (-1,-1), 'MIDDLE'),
        ('LINEABOVE',   (0,0), (-1,0),  0.75, colors.black),
        ('LINEBELOW',   (0,-1),(-1,-1), 0.75, colors.black),
        ('GRID',        (0,0), (-1,-1), 0.25, colors.Color(0.85,0.85,0.85)),
        ('ROWBACKGROUNDS',(0,0),(-1,-1),[colors.white, colors.Color(0.96,0.96,0.96)]),
    ]
    if has_header:
        cmds += [
            ('FONTNAME',    (0,0), (-1,0), 'TNR-B'),
            ('BACKGROUND',  (0,0), (-1,0), colors.Color(0.88,0.88,0.88)),
            ('LINEBELOW',   (0,0), (-1,0), 0.5,  colors.black),
        ]
    return TableStyle(cmds)


def make_pdf_table(data, col_widths, caption, small=False):
    """Return a KeepTogether([caption, table]) flowable."""
    ST = make_styles()
    cap = Paragraph(caption, ST['caption'])
    tbl = Table(data, colWidths=col_widths, repeatRows=1 if len(data)>2 else 0)
    tbl.setStyle(ieee_table_style(has_header=True, small=small))
    return KeepTogether([Spacer(1,4), cap, tbl, Spacer(1,6)])


# ── read all blocks from original PDF ────────────────────────────────────────
def read_pdf_blocks(path):
    doc = pymupdf.open(path)
    blocks = []
    for pno in range(len(doc)):
        page = doc[pno]
        for b in page.get_text('blocks'):
            x0, y0, x1, y1, text, _, btype = b
            if btype != 0:
                continue
            text = text.strip()
            if not text or text in {'1','2','3','4'}:
                continue
            col = 'L' if x0 < 310 else 'R'
            blocks.append({'page': pno+1, 'x0':x0,'y0':y0,'col':col,'text':text})
    return blocks


def build_pdf(out_path, blocks):
    ST = make_styles()

    # ── page templates ────────────────────────────────────────────────────────
    # First page: narrow header frame + two columns below
    HDR_H = 155   # height reserved for title + authors
    hdr_frame = Frame(LM, PH - TM - HDR_H, PW - LM - RM, HDR_H,
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=4,
                      id='hdr')
    col1_p1 = Frame(LM,              BM, COL_W, PH - TM - HDR_H - BM - 4,
                    leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
                    id='col1p1')
    col2_p1 = Frame(LM + COL_W + COL_GAP, BM, COL_W, PH - TM - HDR_H - BM - 4,
                    leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
                    id='col2p1')

    # Subsequent pages: two full-height columns
    col1 = Frame(LM,                   BM, COL_W, BODY_H,
                 leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
                 id='col1')
    col2 = Frame(LM + COL_W + COL_GAP, BM, COL_W, BODY_H,
                 leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
                 id='col2')

    p1_tpl  = PageTemplate(id='p1',  frames=[hdr_frame, col1_p1, col2_p1])
    pN_tpl  = PageTemplate(id='pN',  frames=[col1, col2])

    doc = BaseDocTemplate(out_path, pagesize=letter,
                          leftMargin=LM, rightMargin=RM,
                          topMargin=TM, bottomMargin=BM,
                          pageTemplates=[p1_tpl, pN_tpl])

    story = []

    # ── header ────────────────────────────────────────────────────────────────
    # title (block 0 + 1)
    title_text = (blocks[0]['text'] + ' ' + blocks[1]['text'])
    story.append(Paragraph(title_text, ST['title']))
    story.append(Spacer(1, 6))

    # authors: two-column table in header
    left_auth  = "Tanuj Sindhu\nRegistration Number: 12407538\nDepartment of Computer Science and Engineering\nLovely Professional University\nPhagwara, Punjab, India\nFaculty Guide: Ramanjot"
    right_auth = "Nirnay\nRegistration Number: 12416551\nDepartment of Computer Science and Engineering\nLovely Professional University\nPhagwara, Punjab, India\nFaculty Guide: Ramanjot"

    def auth_p(txt):
        lines = txt.split('\n')
        parts = []
        for i, l in enumerate(lines):
            fn = 'TNR-B' if i == 0 else 'TNR'
            parts.append(f'<font name="{fn}">{l}</font>')
        return Paragraph('<br/>'.join(parts), ST['author'])

    auth_tbl = Table([[auth_p(left_auth), auth_p(right_auth)]],
                     colWidths=[COL_W + COL_GAP/2, COL_W + COL_GAP/2])
    auth_tbl.setStyle(TableStyle([
        ('ALIGN', (0,0),(-1,-1),'CENTER'),
        ('VALIGN',(0,0),(-1,-1),'TOP'),
    ]))
    story.append(auth_tbl)
    story.append(Spacer(1, 4))

    # switch to two-column body
    story.append(NextPageTemplate('pN'))

    # ── abstract + keywords (blocks 8 & 9) ───────────────────────────────────
    abstract_raw = blocks[8]['text']
    # strip the leading "Abstract—" word so we can bold it
    abstract_body = abstract_raw[len('Abstract\u2014'):]
    story.append(Paragraph(
        '<b>Abstract\u2014</b>' + abstract_body.replace('\n', ' '),
        ST['body']
    ))
    story.append(Spacer(1, 3))
    kw_raw = blocks[9]['text']
    story.append(Paragraph(kw_raw.replace('\n', ' '), ST['body']))
    story.append(Spacer(1, 4))

    # helper: clean text, collapse linebreaks
    def para(txt, style='body_indent'):
        return Paragraph(txt.replace('\n', ' ').strip(), ST[style])

    def heading1(txt):
        return Paragraph(txt.strip(), ST['h1'])

    def heading2(txt):
        return Paragraph(txt.strip(), ST['h2'])

    # ── SECTION I ─────────────────────────────────────────────────────────────
    # Indices confirmed:
    # [10]=I. INTRODUCTION  [11][12]=left col body  [13-17]=right col body (continuation)
    story.append(heading1(blocks[10]['text']))
    for idx in [11, 12, 13, 14, 15, 16, 17]:
        story.append(para(blocks[idx]['text']))

    # ── SECTION II ────────────────────────────────────────────────────────────
    # [18][19]=section heading  [20]=A heading  [21-23]=body  [24]=continuation p2
    story.append(heading1(blocks[18]['text'] + ' ' + blocks[19]['text']))
    story.append(heading2(blocks[20]['text']))
    for idx in [21, 22, 23, 24]:
        story.append(para(blocks[idx]['text']))

    # [25]=B heading  [26]=first para  [27]=TABLE I lead-in
    story.append(heading2(blocks[25]['text']))
    story.append(para(blocks[26]['text']))
    story.append(para(blocks[27]['text']))   # lead-in sentence for Table I
    story.append(make_pdf_table(
        TBL1_DATA,
        col_widths=[70, COL_W - 70],
        caption='TABLE I\nThree-Tier System Architecture of FoodLens AI',
    ))
    for idx in [28, 29]:
        story.append(para(blocks[idx]['text']))

    # ── SECTION III ───────────────────────────────────────────────────────────
    # [30][31]=section heading  [32]=A heading  [33-37]=body
    story.append(heading1(blocks[30]['text'] + ' ' + blocks[31]['text']))
    story.append(heading2(blocks[32]['text']))
    for idx in [33, 34, 35, 36, 37]:
        story.append(para(blocks[idx]['text']))

    # [38]=B heading  [39]=body  [40]=lead-in  [41]=subtitle  [42][43]=summary
    story.append(heading2(blocks[38]['text']))
    story.append(para(blocks[39]['text']))
    story.append(para(blocks[40]['text']))       # lead-in paragraph
    story.append(para(blocks[41]['text'], style='body'))   # "INDIAN FOOD CLASSES"
    story.append(para(blocks[42]['text'] + ' ' + blocks[43]['text'], style='body'))
    story.append(make_pdf_table(
        [TBL2_HEADER] + TBL2_ROWS,
        col_widths=[16, 58, 24, 24, 20, 20, 16, 58, 24, 24, 20, 20],
        caption='TABLE II\nDataset Instance Distribution and Stratified Splits Across 30 Indian Food Classes',
        small=True,
    ))

    # ── SECTION IV ────────────────────────────────────────────────────────────
    # [44]=IV heading  [45]=B heading  [46][47]=body  [48]=A heading  [49][50]=body
    story.append(heading1(blocks[44]['text']))
    story.append(heading2(blocks[45]['text']))
    for idx in [46, 47]:
        story.append(para(blocks[idx]['text']))
    story.append(heading2(blocks[48]['text']))
    for idx in [49, 50, 51, 52]:
        story.append(para(blocks[idx]['text']))

    # [53]=D heading  [54-58]=equation paragraphs  [59]=last body
    story.append(heading2(blocks[53]['text']))
    for idx in [54, 55, 56, 57, 58]:
        story.append(para(blocks[idx]['text']))

    # ── SECTION V ─────────────────────────────────────────────────────────────
    # [59][60]=section heading  [61]=B heading  [62]=body  [63]=TABLE III lead-in
    story.append(heading1(blocks[59]['text'] + ' ' + blocks[60]['text']))
    story.append(heading2(blocks[61]['text']))
    story.append(para(blocks[62]['text']))
    story.append(para(blocks[63]['text']))   # TABLE III lead-in
    story.append(make_pdf_table(
        TBL3_DATA,
        col_widths=[80, COL_W - 80],
        caption='TABLE III\nMobileNetV2 Training Configuration and Execution Setup',
    ))

    # [64]=B) Quantitative heading  [65]=first body  [66]=continuation
    story.append(heading2(blocks[64]['text']))
    story.append(para(blocks[65]['text']))
    story.append(para(blocks[66]['text']))

    # [67][68]=TABLE IV label+samples  [69][70]=summary line
    story.append(para(blocks[67]['text'] + ' ' + blocks[68]['text'], style='body'))
    story.append(para(blocks[69]['text'] + ' ' + blocks[70]['text'], style='body'))
    story.append(make_pdf_table(
        [TBL4_HEADER] + TBL4_ROWS,
        col_widths=[16, 60, 30, 28, 28, 16, 60, 30, 28, 28],
        caption='TABLE IV\nPer-Class Evaluation Metrics on the Held-Out Test Set (1,104 Samples)',
        small=True,
    ))

    for idx in [71, 72]:
        story.append(para(blocks[idx]['text']))

    # [73]=C heading  [74][75][76]=body
    story.append(heading2(blocks[73]['text']))
    for idx in [74, 75, 76]:
        story.append(para(blocks[idx]['text']))

    # ── SECTION VI ────────────────────────────────────────────────────────────
    # [77][78][79]=section heading  [80]=A heading  [81][82]=body
    story.append(heading1(
        blocks[77]['text'] + ' ' + blocks[78]['text'] + ' ' + blocks[79]['text']
    ))
    story.append(heading2(blocks[80]['text']))
    for idx in [81, 82]:
        story.append(para(blocks[idx]['text']))

    # [83]=B/C heading  [84]=body  [85]=TABLE V lead-in
    story.append(heading2(blocks[83]['text']))
    story.append(para(blocks[84]['text']))
    story.append(para(blocks[85]['text']))   # TABLE V lead-in
    story.append(make_pdf_table(
        TBL5_DATA,
        col_widths=[70, 55, 42, 28, 32, 28],
        caption='TABLE V\nNutritional Profiling of 30 Selected Indian Food Dishes',
        small=True,
    ))

    # ── SECTION VII ───────────────────────────────────────────────────────────
    # [86]=VII heading  [87]=A heading  [88-91]=body  [90]=fig caption  [91]=body
    story.append(heading1(blocks[86]['text']))
    story.append(heading2(blocks[87]['text']))
    for idx in [88, 89, 90, 91]:
        story.append(para(blocks[idx]['text']))

    # [92]=B heading  [93][94][95]=body
    story.append(heading2(blocks[92]['text']))
    for idx in [93, 94, 95]:
        story.append(para(blocks[idx]['text']))

    # ── SECTION VIII ──────────────────────────────────────────────────────────
    # [96]=VIII heading  [97][98]=body
    story.append(heading1(blocks[96]['text']))
    for idx in [97, 98]:
        story.append(para(blocks[idx]['text']))

    # [99]=ACKNOWLEDGMENT  [100]=body
    story.append(heading1(blocks[99]['text']))
    story.append(para(blocks[100]['text']))

    # [101]=REFERENCES  [102-105]=ref blocks
    story.append(heading1(blocks[101]['text']))
    for idx in [102, 103, 104, 105]:
        story.append(Paragraph(blocks[idx]['text'].replace('\n', ' '), ST['ref']))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[PDF] Written: {out_path}")


# ═════════════════════════════════════════════════════════════════════════════
# SECTION B – DOCX GENERATION
# ═════════════════════════════════════════════════════════════════════════════

def set_cell_margins(cell, top=25, bot=25, left=35, right=35):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bot}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)

def set_ieee_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top    w:val="single" w:sz="6"  w:space="0" w:color="000000"/>'
        '<w:left   w:val="none"   w:sz="0"  w:space="0" w:color="auto"/>'
        '<w:bottom w:val="single" w:sz="8"  w:space="0" w:color="000000"/>'
        '<w:right  w:val="none"   w:sz="0"  w:space="0" w:color="auto"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        '<w:insideV w:val="none"   w:sz="0" w:space="0" w:color="auto"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)

def shade_row(row, hex_color='EEEEEE'):
    for cell in row.cells:
        tcPr = cell._tc.get_or_add_tcPr()
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{hex_color}"/>')
        tcPr.append(shd)

def set_cell_width(cell, twips):
    tcPr = cell._tc.get_or_add_tcPr()
    tcW = parse_xml(f'<w:tcW {nsdecls("w")} w:w="{twips}" w:type="dxa"/>')
    tcPr.append(tcW)

def add_docx_table(doc_obj, data, col_twips, caption, bold_header=True):
    """Add caption paragraph then an IEEE-styled table to a docx document."""
    cap_p = doc_obj.add_paragraph()
    cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cap_p.add_run(caption)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(8)
    run.bold = True

    tbl = doc_obj.add_table(rows=0, cols=len(data[0]))
    set_ieee_borders(tbl)
    tbl.alignment = 1  # center

    for ri, row_data in enumerate(data):
        row = tbl.add_row()
        for ci, cell_text in enumerate(row_data):
            cell = row.cells[ci]
            cell.text = ''
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(str(cell_text))
            run.font.name = 'Times New Roman'
            run.font.size = Pt(7.5)
            run.bold = (ri == 0 and bold_header)
            set_cell_margins(cell)
            if col_twips:
                set_cell_width(cell, col_twips[ci])
        if ri == 0 and bold_header:
            shade_row(row, 'E0E0E0')
        elif ri % 2 == 0:
            shade_row(row, 'F5F5F5')

    doc_obj.add_paragraph()   # small spacer after table

def add_heading(doc_obj, text, level=1, font_size=9):
    p = doc_obj.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if level == 1 else WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    run.bold = True
    run.italic = (level >= 2)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(font_size)

def add_body(doc_obj, text, indent=True):
    p = doc_obj.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.first_line_indent = Inches(0.2) if indent else None
    pf.space_after = Pt(2)
    run = p.add_run(text.replace('\n', ' ').strip())
    run.font.name = 'Times New Roman'
    run.font.size = Pt(9)


def build_docx(out_path, blocks):
    d = docx.Document()

    # Page: letter, 2 columns, IEEE margins
    sec = d.sections[0]
    sec.page_width  = Inches(8.5)
    sec.page_height = Inches(11)
    sec.left_margin   = Inches(LM/72)
    sec.right_margin  = Inches(RM/72)
    sec.top_margin    = Inches(TM/72)
    sec.bottom_margin = Inches(BM/72)

    # Set 2-column layout on section
    sectPr = sec._sectPr
    # Remove any existing cols element and add fresh one
    for child in list(sectPr):
        if child.tag == qn('w:cols'):
            sectPr.remove(child)
    cols_el = parse_xml(f'<w:cols {nsdecls("w")} w:num="2" w:space="220"/>')
    sectPr.append(cols_el)

    # Title
    title_p = d.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t_run = title_p.add_run(blocks[0]['text'] + ' ' + blocks[1]['text'])
    t_run.font.name = 'Times New Roman'
    t_run.font.size = Pt(16)
    t_run.bold = True

    # Authors
    for auth_line in [
        'Tanuj Sindhu\t\t\t\tNirnay',
        'Reg. No. 12407538\t\t\t\tReg. No. 12416551',
        'Dept. of CS & Eng., Lovely Professional University, Phagwara, Punjab, India',
        'Faculty Guide: Ramanjot',
    ]:
        p = d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(auth_line)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(9)

    d.add_paragraph()

    # Abstract
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r1 = p.add_run('Abstract\u2014')
    r1.bold = True; r1.font.name = 'Times New Roman'; r1.font.size = Pt(9)
    r2 = p.add_run(blocks[8]['text'][len('Abstract\u2014'):].replace('\n', ' ').strip())
    r2.font.name = 'Times New Roman'; r2.font.size = Pt(9)

    add_body(d, blocks[9]['text'], indent=False)

    # I. INTRODUCTION  [10]=heading  [11-17]=body
    add_heading(d, blocks[10]['text'])
    for idx in [11, 12, 13, 14, 15, 16, 17]:
        add_body(d, blocks[idx]['text'])

    # II. ARCHITECTURE  [18][19]=heading  [20]=A heading  [21-23,24]=body
    add_heading(d, blocks[18]['text'] + ' ' + blocks[19]['text'])
    add_heading(d, blocks[20]['text'], level=2)
    for idx in [21, 22, 23, 24]:
        add_body(d, blocks[idx]['text'])

    # [25]=B heading  [26]=body  [27]=TABLE I lead-in
    add_heading(d, blocks[25]['text'], level=2)
    add_body(d, blocks[26]['text'])
    add_body(d, blocks[27]['text'])   # lead-in for Table I

    # TABLE I
    add_docx_table(d, TBL1_DATA,
                   col_twips=[1500, 3500],
                   caption='TABLE I: Three-Tier System Architecture of FoodLens AI')

    for idx in [28, 29]:
        add_body(d, blocks[idx]['text'])

    # III. DATASET  [30][31]=heading  [32]=A heading  [33-37]=body
    add_heading(d, blocks[30]['text'] + ' ' + blocks[31]['text'])
    add_heading(d, blocks[32]['text'], level=2)
    for idx in [33, 34, 35, 36, 37]:
        add_body(d, blocks[idx]['text'])

    # [38]=B heading  [39-40]=body  [41]=subtitle  [42][43]=summary
    add_heading(d, blocks[38]['text'], level=2)
    for idx in [39, 40]:
        add_body(d, blocks[idx]['text'])
    add_body(d, blocks[41]['text'], indent=False)
    add_body(d, blocks[42]['text'] + ' ' + blocks[43]['text'], indent=False)

    # TABLE II
    add_docx_table(d, [TBL2_HEADER] + TBL2_ROWS,
                   col_twips=[250, 850, 380, 380, 300, 300]*2,
                   caption='TABLE II: Dataset Instance Distribution and Stratified Splits Across 30 Indian Food Classes')

    # IV. METHODOLOGY  [44]=heading  [45]=B heading  [46][47]=body
    add_heading(d, blocks[44]['text'])
    add_heading(d, blocks[45]['text'], level=2)
    for idx in [46, 47]:
        add_body(d, blocks[idx]['text'])

    # [48]=A heading  [49][50][51][52]=body
    add_heading(d, blocks[48]['text'], level=2)
    for idx in [49, 50, 51, 52]:
        add_body(d, blocks[idx]['text'])

    # [53]=D heading  [54-58]=equation paragraphs
    add_heading(d, blocks[53]['text'], level=2)
    for idx in [54, 55, 56, 57, 58]:
        add_body(d, blocks[idx]['text'])

    # V. EXPERIMENTAL  [59][60]=heading  [61]=B heading  [62]=body  [63]=TABLE III lead-in
    add_heading(d, blocks[59]['text'] + ' ' + blocks[60]['text'])
    add_heading(d, blocks[61]['text'], level=2)
    add_body(d, blocks[62]['text'])
    add_body(d, blocks[63]['text'])   # lead-in for Table III

    # TABLE III
    add_docx_table(d, TBL3_DATA,
                   col_twips=[1400, 4000],
                   caption='TABLE III: MobileNetV2 Training Configuration and Execution Setup')

    # [64]=B) Quantitative heading  [65]=body  [66]=continuation
    add_heading(d, blocks[64]['text'], level=2)
    for idx in [65, 66]:
        add_body(d, blocks[idx]['text'])

    # [67][68]=TABLE IV label  [69][70]=summary line
    add_body(d, blocks[67]['text'] + ' ' + blocks[68]['text'], indent=False)
    add_body(d, blocks[69]['text'] + ' ' + blocks[70]['text'], indent=False)

    # TABLE IV
    add_docx_table(d, [TBL4_HEADER] + TBL4_ROWS,
                   col_twips=[250, 900, 450, 420, 420]*2,
                   caption='TABLE IV: Per-Class Evaluation Metrics on the Held-Out Test Set (1,104 Samples)')

    for idx in [71, 72]:
        add_body(d, blocks[idx]['text'])

    # [73]=C heading  [74][75][76]=body
    add_heading(d, blocks[73]['text'], level=2)
    for idx in [74, 75, 76]:
        add_body(d, blocks[idx]['text'])

    # VI. FOOD RECOGNITION  [77][78][79]=heading  [80]=A heading  [81][82]=body
    add_heading(d, blocks[77]['text'] + ' ' + blocks[78]['text'] + ' ' + blocks[79]['text'])
    add_heading(d, blocks[80]['text'], level=2)
    for idx in [81, 82]:
        add_body(d, blocks[idx]['text'])

    # [83]=B/C heading  [84]=body  [85]=TABLE V lead-in
    add_heading(d, blocks[83]['text'], level=2)
    add_body(d, blocks[84]['text'])
    add_body(d, blocks[85]['text'])   # lead-in for Table V

    # TABLE V
    add_docx_table(d, TBL5_DATA,
                   col_twips=[1100, 870, 660, 440, 500, 440],
                   caption='TABLE V: Nutritional Profiling of 30 Selected Indian Food Dishes')

    # VII. FULL-STACK  [86]=heading  [87]=A heading  [88-91]=body
    add_heading(d, blocks[86]['text'])
    add_heading(d, blocks[87]['text'], level=2)
    for idx in [88, 89, 90, 91]:
        add_body(d, blocks[idx]['text'])

    # [92]=B heading  [93][94][95]=body
    add_heading(d, blocks[92]['text'], level=2)
    for idx in [93, 94, 95]:
        add_body(d, blocks[idx]['text'])

    # VIII. CONCLUSION  [96]=heading  [97][98]=body
    add_heading(d, blocks[96]['text'])
    for idx in [97, 98]:
        add_body(d, blocks[idx]['text'])

    # ACKNOWLEDGMENT  [99]=heading  [100]=body
    add_heading(d, blocks[99]['text'])
    add_body(d, blocks[100]['text'])

    # REFERENCES  [101]=heading  [102-105]=ref blocks
    add_heading(d, blocks[101]['text'])
    for idx in [102, 103, 104, 105]:
        add_body(d, blocks[idx]['text'], indent=False)

    d.save(out_path)
    print(f"[DOCX] Written: {out_path}")


# ═════════════════════════════════════════════════════════════════════════════
# MAIN
# ═════════════════════════════════════════════════════════════════════════════
if __name__ == '__main__':
    print("Reading PDF blocks …")
    blocks = read_pdf_blocks('FoodLens.pdf')
    print(f"  → {len(blocks)} content blocks found")

    print("Building PDF …")
    build_pdf('FoodLens_IEEE_Final.pdf', blocks)

    print("Building DOCX …")
    build_docx('FoodLens_IEEE_Final.docx', blocks)

    print("\nDone.")
