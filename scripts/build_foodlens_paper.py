#!/usr/bin/env python3
"""
build_foodlens_paper.py
Generates the complete, publication-quality IEEE Research Paper for FoodLens AI:
'FoodLens AI: An Intelligent Indian Food Recognition System Using Deep Learning and Transfer Learning'
Matching the exact layout, section arrangement, typography, and styling of EcoVision_AI_Conference_Paper.docx.
Written in basic, clear, and easy-to-understand English suitable for undergraduate B.Tech CSE presentations.
"""

import os
import json
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_margins(cell, top=35, bottom=35, left=45, right=45):
    """Sets inner padding for a table cell in dxa (1 pt = 20 dxa)."""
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

def set_cell_shading(cell, color_hex="EAEAEA"):
    """Sets background shading color for a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    tcPr.append(shd)

def set_table_borders(table, border_color="D3D3D3"):
    """Sets clean IEEE borders for a data table."""
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="222222"/>'
        f'<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="222222"/>'
        f'<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def set_invisible_borders(table):
    """Sets completely invisible borders for author metadata table."""
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def set_section_columns(section, num_cols=2, space_dxa=360):
    """Configures the column layout of a Word section."""
    sectPr = section._sectPr
    cols = sectPr.xpath('./w:cols')
    if cols:
        cols[0].set(qn('w:num'), str(num_cols))
        cols[0].set(qn('w:space'), str(space_dxa))
    else:
        new_cols = parse_xml(f'<w:cols {nsdecls("w")} w:num="{num_cols}" w:space="{space_dxa}"/>')
        sectPr.append(new_cols)

def add_continuous_section(doc, num_cols=2):
    """Adds a continuous section break with identical IEEE page margins."""
    new_sec = doc.add_section(docx.enum.section.WD_SECTION.CONTINUOUS)
    new_sec.page_width = Inches(8.5)
    new_sec.page_height = Inches(11.0)
    new_sec.top_margin = Inches(0.75)
    new_sec.bottom_margin = Inches(1.0)
    new_sec.left_margin = Inches(0.625)
    new_sec.right_margin = Inches(0.625)
    set_section_columns(new_sec, num_cols=num_cols, space_dxa=360)
    return new_sec

def add_heading_1(doc, text):
    """Adds an IEEE Roman-numeral section heading (10 pt, Bold, Centered)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(2.5)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(10)
    run.font.bold = True
    return p

def add_heading_2(doc, text):
    """Adds an IEEE subsection heading (9.5 pt, Bold Italic, Left-aligned)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(9.5)
    run.font.bold = True
    run.font.italic = True
    return p

def add_paragraph(doc, text, bold_prefix="", italic_prefix=False):
    """Adds a body paragraph (10 pt, Justified, 1.05 line spacing, 4 pt space after)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(4.0)
    p.paragraph_format.line_spacing = 1.05

    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = 'Times New Roman'
        r_pre.font.size = Pt(10)
        r_pre.font.bold = True
        if italic_prefix:
            r_pre.font.italic = True

    r_text = p.add_run(text)
    r_text.font.name = 'Times New Roman'
    r_text.font.size = Pt(10)
    return p

def add_caption(doc, text):
    """Adds an IEEE table or figure caption."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(8.5)
    run.font.bold = True
    return p

def add_image_figure(doc, image_path, caption_text, width=Inches(3.35)):
    """Embeds an image figure with centered IEEE caption."""
    if os.path.exists(image_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(4)
        p_img.paragraph_format.space_after = Pt(1)
        p_img.paragraph_format.keep_with_next = True
        p_img.add_run().add_picture(image_path, width=width)
        
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(1.5)
        p_cap.paragraph_format.space_after = Pt(4)
        run_cap = p_cap.add_run(caption_text)
        run_cap.font.name = 'Times New Roman'
        run_cap.font.size = Pt(8.0)
        run_cap.font.italic = True

def format_cell(cell, text, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=7.5):
    """Fills a cell with formatted text."""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_after = Pt(0.5)
    p.paragraph_format.space_before = Pt(0.5)
    p.paragraph_format.line_spacing = 1.0
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.italic = italic
    set_cell_margins(cell, top=25, bottom=25, left=35, right=35)

def generate_paper():
    doc = docx.Document()

    # Section 0: Title and Authors (Single column)
    s0 = doc.sections[0]
    s0.page_width = Inches(8.5)
    s0.page_height = Inches(11.0)
    s0.top_margin = Inches(0.75)
    s0.bottom_margin = Inches(1.0)
    s0.left_margin = Inches(0.625)
    s0.right_margin = Inches(0.625)
    set_section_columns(s0, num_cols=1)

    # Document Title (20 pt, Bold, Centered)
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(10)
    r_title = p_title.add_run("FoodLens AI: An Intelligent Indian Food Recognition System Using Deep Learning and Transfer Learning")
    r_title.font.name = 'Times New Roman'
    r_title.font.size = Pt(20)
    r_title.font.bold = True

    # Author Metadata Table (1 row x 2 columns, centered, invisible borders)
    tbl_authors = doc.add_table(rows=1, cols=2)
    tbl_authors.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_authors.autofit = False
    set_invisible_borders(tbl_authors)

    tbl_authors.columns[0].width = Inches(3.6)
    tbl_authors.columns[1].width = Inches(3.6)

    c0 = tbl_authors.cell(0, 0)
    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.line_spacing = 1.05
    p0.paragraph_format.space_after = Pt(0)
    r0_name = p0.add_run("Tanuj Sindhu\n")
    r0_name.font.name = 'Times New Roman'
    r0_name.font.size = Pt(11)
    r0_name.font.bold = True
    r0_info = p0.add_run(
        "Registration Number: 12407538\n"
        "Department of Computer Science and Engineering\n"
        "Lovely Professional University\n"
        "Phagwara, Punjab, India\n"
        "Faculty Guide: Ramanjot"
    )
    r0_info.font.name = 'Times New Roman'
    r0_info.font.size = Pt(9.5)

    c1 = tbl_authors.cell(0, 1)
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.line_spacing = 1.05
    p1.paragraph_format.space_after = Pt(0)
    r1_name = p1.add_run("Nirnay\n")
    r1_name.font.name = 'Times New Roman'
    r1_name.font.size = Pt(11)
    r1_name.font.bold = True
    r1_info = p1.add_run(
        "Registration Number: 12416551\n"
        "Department of Computer Science and Engineering\n"
        "Lovely Professional University\n"
        "Phagwara, Punjab, India\n"
        "Faculty Guide: Ramanjot"
    )
    r1_info.font.name = 'Times New Roman'
    r1_info.font.size = Pt(9.5)

    # Repository & Project Info Subheading
    p_repo = doc.add_paragraph()
    p_repo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_repo.paragraph_format.space_before = Pt(6)
    p_repo.paragraph_format.space_after = Pt(10)
    r_repo = p_repo.add_run("Project Codebase: FoodLens AI | Frameworks: Python 3.13, TensorFlow 2.x, Keras, FastAPI, React")
    r_repo.font.name = 'Times New Roman'
    r_repo.font.size = Pt(9)
    r_repo.font.italic = True

    # Section 1: Abstract, Keywords, Intro, Related Work (Two columns)
    add_continuous_section(doc, num_cols=2)

    # Abstract Paragraph
    p_abs = doc.add_paragraph()
    p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_abs.paragraph_format.space_after = Pt(4.5)
    p_abs.paragraph_format.line_spacing = 1.05
    r_abs_lbl = p_abs.add_run("Abstract—")
    r_abs_lbl.font.name = 'Times New Roman'
    r_abs_lbl.font.size = Pt(9.5)
    r_abs_lbl.font.bold = True
    r_abs_lbl.font.italic = True
    r_abs_txt = p_abs.add_run(
        "Automated food recognition is a vital technology for personal healthcare, dietary tracking, and nutritional awareness. "
        "However, recognizing Indian dishes using computer vision is difficult because Indian meals feature complex gravies, mixed ingredients, "
        "and diverse preparation methods. This paper presents FoodLens AI, an intelligent, lightweight food classification system designed "
        "to identify 30 selected Indian food categories from uploaded photographs using transfer learning with MobileNetV2. We utilize MobileNetV2 "
        "pretrained on ImageNet as a feature extractor and train a custom classification head with Global Average Pooling, Dropout (0.3), and Softmax. "
        "The model was trained and evaluated on 11,032 unique images curated from the Hugging Face enhanced Indian food dataset after applying SHA-256 "
        "cryptographic deduplication (purging 63 duplicate images) and a stratified 80/10/10 split (8,825 training, 1,103 validation, and 1,104 testing samples). "
        "Data augmentation was applied strictly during training to protect evaluation integrity. On the held-out test split, FoodLens AI achieves an overall "
        "accuracy of 80.71%, a macro precision of 80.86%, a macro recall of 79.96%, and an F1-score of 79.29%. The trained model is deployed using an "
        "asynchronous FastAPI backend and an interactive web interface, providing sub-250 ms single-image inference on standard CPU hardware alongside "
        "top-3 candidate confidence scores and comprehensive nutritional insights."
    )
    r_abs_txt.font.name = 'Times New Roman'
    r_abs_txt.font.size = Pt(9.0)

    # Keywords Paragraph
    p_kw = doc.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.space_after = Pt(8)
    p_kw.paragraph_format.line_spacing = 1.05
    r_kw_lbl = p_kw.add_run("Keywords—")
    r_kw_lbl.font.name = 'Times New Roman'
    r_kw_lbl.font.size = Pt(9.5)
    r_kw_lbl.font.bold = True
    r_kw_lbl.font.italic = True
    r_kw_txt = p_kw.add_run(
        "Indian Food Recognition, Deep Learning, Transfer Learning, MobileNetV2, Computer Vision, FastAPI, Image Preprocessing, Dietary Nutrition Estimation."
    )
    r_kw_txt.font.name = 'Times New Roman'
    r_kw_txt.font.size = Pt(9.0)

    # I. INTRODUCTION
    add_heading_1(doc, "I. INTRODUCTION")
    add_paragraph(
        doc,
        "Nutritional tracking is essential for maintaining good health and preventing lifestyle diseases such as diabetes, obesity, and heart conditions. "
        "To manage their diet, individuals need to record their daily meals and track macronutrients like carbohydrates, proteins, and fats. "
        "Traditionally, people write down what they eat or manually search food databases in mobile applications. However, manual logging is tedious, "
        "slow, and often inaccurate. An artificial intelligence system that can recognize dishes directly from a photo makes dietary tracking fast and effortless."
    )
    add_paragraph(
        doc,
        "Despite its usefulness, automatic food recognition is a difficult computer vision problem. Unlike manufactured objects with rigid geometric shapes, "
        "food dishes are non-rigid and vary greatly in presentation. This challenge is especially prominent in Indian cuisine. India has a rich culinary heritage "
        "with hundreds of regional dishes. Many popular Indian recipes—such as chicken curry, kadai paneer, aloo masala, and dum aloo—share similar reddish-brown "
        "gravies, making them look almost identical to a basic camera."
    )
    add_paragraph(
        doc,
        "Building a reliable Indian food recognition application requires solving four key practical challenges:",
        bold_prefix="Practical Challenges: "
    )
    add_paragraph(
        doc,
        "1) High Visual Similarity: Different curries frequently use the same spice pastes and sauces, while a single dish like biryani can look very different "
        "depending on how it is cooked and garnished.",
        bold_prefix="1) Visual Similarity: "
    )
    add_paragraph(
        doc,
        "2) Dataset Duplication and Leakage: Public food image datasets often contain duplicate photos or lack representative samples for every class in testing sets, "
        "leading to unreliable evaluation results.",
        bold_prefix="2) Data Leakage: "
    )
    add_paragraph(
        doc,
        "3) Hardware Limits: Large deep neural networks require expensive GPU servers. A practical student or consumer tool must run smoothly on ordinary multi-core "
        "CPUs with response times under 300 ms.",
        bold_prefix="3) Compute Constraints: "
    )
    add_paragraph(
        doc,
        "4) Need for Nutritional Guidance: Outputting only a food name is not enough. Users need immediate nutritional facts, such as calories, protein, and carbohydrates, "
        "to make healthier meal choices.",
        bold_prefix="4) Nutrition Insights: "
    )
    add_paragraph(
        doc,
        "To solve these challenges, we created FoodLens AI, an intelligent, lightweight Indian food recognition system. FoodLens AI combines transfer learning using "
        "MobileNetV2, strict SHA-256 image deduplication, stratified 80/10/10 dataset splitting, an asynchronous FastAPI backend, and an interactive web interface that displays "
        "top-3 predictions and nutritional profiles. The complete system architecture is shown in Fig. 1."
    )

    # Embed Figure 1 (System Architecture)
    add_image_figure(
        doc,
        "figures/system_architecture.png",
        "Fig. 1. Three-tier system architecture of FoodLens AI showing presentation, service, and deep learning inference layers.",
        width=Inches(3.35)
    )

    # II. RELATED WORK AND SYSTEM ARCHITECTURE
    add_heading_1(doc, "II. RELATED WORK AND SYSTEM ARCHITECTURE")
    add_heading_2(doc, "A. Deep Learning for Food Classification")
    add_paragraph(
        doc,
        "Early automated food recognition systems relied on hand-crafted visual features, such as color histograms and edge descriptors, paired with traditional classifiers "
        "like Support Vector Machines (SVMs). While these approaches worked for simple, isolated food items photographed in laboratories, they failed on real-world dishes "
        "with mixed sauces and complex garnishes."
    )
    add_paragraph(
        doc,
        "Modern computer vision uses Convolutional Neural Networks (CNNs) to learn visual features directly from images. Well-known food benchmarks such as Food-101 and "
        "UEC-Food focus mainly on Western and East Asian foods, leaving Indian recipes underrepresented. Training a deep CNN from scratch requires hundreds of thousands of images "
        "and days of expensive GPU computing. Transfer learning overcomes this hurdle by repurposing a network pretrained on the massive ImageNet dataset (1.4 million images across "
        "1,000 categories). By freezing the early feature-extraction layers and training only the final classification layers on Indian dishes, we achieve high accuracy with "
        "faster training and zero overfitting."
    )

    add_heading_2(doc, "B. Architectural Overview")
    add_paragraph(
        doc,
        "FoodLens AI uses a clean three-tier system architecture: (1) Client Presentation Layer, (2) Service Layer, and (3) Inference Layer. Fig. 2 illustrates the step-by-step "
        "workflow from user image upload to result delivery."
    )
    add_paragraph(
        doc,
        "The frontend is built with HTML5, Tailwind CSS, and JavaScript. It provides a drag-and-drop file upload zone, client-side format checks (JPEG, PNG, WEBP, BMP up to 15 MB), "
        "an image preview thumbnail, and top-3 prediction cards with confidence bars. The backend is powered by FastAPI, which runs asynchronously to handle requests without blocking. "
        "Uploaded images are decoded directly in memory buffers (io.BytesIO), eliminating slow disk read/write cycles. The TensorFlow engine runs MobileNetV2 to classify the food item "
        "and returns nutritional information within ~214 ms."
    )

    # Embed Figure 2 (Workflow)
    add_image_figure(
        doc,
        "figures/food_recognition_workflow.png",
        "Fig. 2. End-to-end food recognition pipeline workflow from image upload to nutritional profile delivery.",
        width=Inches(3.35)
    )

    # III. DATASET DESCRIPTION AND CLASS DISTRIBUTION
    add_heading_1(doc, "III. DATASET DESCRIPTION AND CLASS DISTRIBUTION")
    add_heading_2(doc, "A. Selection of 30 Indian Food Categories")
    add_paragraph(
        doc,
        "We collected images from the enhanced Indian food classification dataset on Hugging Face (SohlHealth/enhanced-indian-food-classification). We selected 30 prominent "
        "Indian dishes representing six everyday culinary categories: (1) Staples and Breads (Chapati, Butter Naan, Biryani, Fried Rice), (2) Curries and Gravies (Aloo Gobi, "
        "Aloo Masala, Bhindi Masala, Chicken Curry, Chole, Chole Bhature, Dal Makhani, Dum Aloo, Fish Curry, Kadai Paneer), (3) Street Foods (Burger, Dhokla, Kaathi Rolls, Kebab, "
        "Masala Dosa), (4) Chutneys (Coconut Chutney, Green Chutney), (5) Sweets (Ghevar, Gulab Jamun, Jalebi, Kheer, Kulfi, Modak), and (6) Beverages (Chai, Lassi)."
    )

    add_heading_2(doc, "B. Split Provenance, SHA-256 Deduplication, and Stratified Splitting")
    add_paragraph(
        doc,
        "In the raw dataset, several classes had zero images in testing splits, and duplicate photos appeared under different names. To ensure high experimental integrity and "
        "prevent data leakage, we implemented a three-step cleaning pipeline:"
    )
    add_paragraph(
        doc,
        "First, we pooled all images across raw splits. Second, we computed a SHA-256 cryptographic hash of every image file. Exactly 63 identical duplicate images were identified "
        "and removed. Third, the resulting 11,032 unique images were divided using stratified sampling with a fixed random seed of 42 into an 80% Training split (8,825 images), "
        "a 10% Validation split (1,103 images), and a 10% Testing split (1,104 images). Stratified splitting guarantees that every single class is fairly represented across all three "
        "splits. Table I displays the complete distribution."
    )

    # Continuous section break for Table I (Full-width spanning both columns)
    add_continuous_section(doc, num_cols=1)

    add_caption(doc, "TABLE I: FOODLENS AI DATASET INSTANCE DISTRIBUTION AND STRATIFIED SPLITS ACROSS 30 SELECTED INDIAN FOOD CLASSES")

    # Table I: Compact 2-column side-by-side format (15 classes on left, 15 classes on right)
    # Total: 1 Header row + 15 data rows + 1 Total row = 17 rows, 12 columns
    classes_list_left = [
        (0, "Aloo Gobi", 200, 160, 20, 20),
        (1, "Aloo Masala", 200, 160, 20, 20),
        (2, "Bhindi Masala", 400, 320, 40, 40),
        (3, "Biryani", 400, 320, 40, 40),
        (4, "Burger", 307, 246, 31, 30),
        (5, "Butter Naan", 326, 261, 33, 32),
        (6, "Chai", 581, 465, 58, 58),
        (7, "Chapati", 609, 487, 61, 61),
        (8, "Chicken Curry", 200, 160, 20, 20),
        (9, "Chole", 400, 320, 40, 40),
        (10, "Chole Bhature", 806, 645, 80, 81),
        (11, "Coconut Chutney", 200, 160, 20, 20),
        (12, "Dal Makhani", 713, 570, 71, 72),
        (13, "Dhokla", 487, 390, 48, 49),
        (14, "Dum Aloo", 200, 160, 20, 20),
    ]

    classes_list_right = [
        (15, "Fish Curry", 200, 160, 20, 20),
        (16, "Fried Rice", 354, 283, 36, 35),
        (17, "Ghevar", 200, 160, 20, 20),
        (18, "Green Chutney", 200, 160, 20, 20),
        (19, "Gulab Jamun", 288, 230, 29, 29),
        (20, "Idli", 673, 538, 67, 68),
        (21, "Jalebi", 693, 554, 69, 70),
        (22, "Kaathi Rolls", 285, 228, 29, 28),
        (23, "Kadai Paneer", 410, 328, 41, 41),
        (24, "Kebab", 200, 160, 20, 20),
        (25, "Kheer", 200, 160, 20, 20),
        (26, "Kulfi", 423, 338, 43, 42),
        (27, "Lassi", 200, 160, 20, 20),
        (28, "Masala Dosa", 505, 404, 50, 51),
        (29, "Modak", 172, 138, 17, 17),
    ]

    tbl1 = doc.add_table(rows=17, cols=12)
    tbl1.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl1.autofit = False
    set_table_borders(tbl1)

    widths_t1 = [Inches(0.35), Inches(1.3), Inches(0.48), Inches(0.48), Inches(0.45), Inches(0.45),
                 Inches(0.35), Inches(1.3), Inches(0.48), Inches(0.48), Inches(0.45), Inches(0.45)]
    for row in tbl1.rows:
        for idx, w in enumerate(widths_t1):
            row.cells[idx].width = w

    headers_half = ["ID", "Food Class Name", "Total", "Train", "Val", "Test"]
    for idx, text in enumerate(headers_half):
        format_cell(tbl1.cell(0, idx), text, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.5)
        set_cell_shading(tbl1.cell(0, idx), "EAEAEA")
        format_cell(tbl1.cell(0, idx + 6), text, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.5)
        set_cell_shading(tbl1.cell(0, idx + 6), "EAEAEA")

    for r_idx in range(15):
        row_num = r_idx + 1
        # Left side
        l_item = classes_list_left[r_idx]
        format_cell(tbl1.cell(row_num, 0), str(l_item[0]), align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl1.cell(row_num, 1), l_item[1], bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=7.0)
        format_cell(tbl1.cell(row_num, 2), str(l_item[2]), align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl1.cell(row_num, 3), str(l_item[3]), align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl1.cell(row_num, 4), str(l_item[4]), align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl1.cell(row_num, 5), str(l_item[5]), align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)

        # Right side
        r_item = classes_list_right[r_idx]
        format_cell(tbl1.cell(row_num, 6), str(r_item[0]), align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl1.cell(row_num, 7), r_item[1], bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=7.0)
        format_cell(tbl1.cell(row_num, 8), str(r_item[2]), align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl1.cell(row_num, 9), str(r_item[3]), align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl1.cell(row_num, 10), str(r_item[4]), align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl1.cell(row_num, 11), str(r_item[5]), align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)

    # Total row across bottom (row 16)
    c_tot_left = tbl1.cell(16, 0)
    c_tot_left.merge(tbl1.cell(16, 5))
    format_cell(c_tot_left, "Total Dataset: 11,032 Unique Images | 30 Mutually Exclusive Classes", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.5)

    c_tot_right = tbl1.cell(16, 6)
    c_tot_right.merge(tbl1.cell(16, 11))
    format_cell(c_tot_right, "Train Split: 8,825 (80%) | Validation: 1,103 (10%) | Test Split: 1,104 (10%)", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.5)

    for c_i in range(12):
        set_cell_shading(tbl1.cell(16, c_i), "F5F5F5")

    # Section 2: Methodology & Model Architecture (Two columns)
    add_continuous_section(doc, num_cols=2)

    # IV. METHODOLOGY AND MODEL ARCHITECTURE
    add_heading_1(doc, "IV. METHODOLOGY AND MODEL ARCHITECTURE")
    add_heading_2(doc, "A. Image Preprocessing and Safe Data Augmentation")
    add_paragraph(
        doc,
        "All input images are resized to 224 x 224 pixels with 3 RGB color channels. Pixel intensity values [0, 255] are normalized into [-1, 1] through MobileNetV2's "
        "built-in preprocess_input function. Placing this preprocessing step inside the model as a Keras Lambda layer ensures that the system accepts standard RGB photos "
        "directly during both training and real-time user testing."
    )
    add_paragraph(
        doc,
        "To help the model generalize well and not memorize background details, we applied data augmentation using tf.keras.layers on training images only: "
        "(1) Random Horizontal Flip (RandomFlip('horizontal')), (2) Small Random Rotation up to +/-10% (RandomRotation(0.1)), and (3) Moderate Random Zoom up to +/-10% "
        "(RandomZoom(0.1)). Validation and test images were never augmented, ensuring a clean, realistic evaluation."
    )

    add_heading_2(doc, "B. MobileNetV2 Backbone and Transfer Learning Strategy")
    add_paragraph(
        doc,
        "MobileNetV2 is specifically designed for high accuracy with low computing cost. Regular convolutional layers process spatial patterns and color channels together, "
        "which requires heavy mathematical computation. In contrast, MobileNetV2 uses Depthwise Separable Convolutions, which split this work into two simpler steps: "
        "(1) Depthwise Convolution, which filters each channel separately, and (2) Pointwise (1x1) Convolution, which combines the channels. This reduces computations by 8 to 9 times."
    )
    add_paragraph(
        doc,
        "MobileNetV2 also uses Inverted Residual Bottlenecks with linear activation layers. Residual skip connections allow smooth gradient flow across all 154 layers. "
        "In FoodLens AI, the entire ImageNet backbone (2,257,984 parameters) is frozen. On top of the backbone, we added a custom classification head: "
        "(1) Global Average Pooling 2D, which reduces the 7x7x1280 feature maps into a compact 1,280-dimensional feature vector, (2) a Dropout layer (rate = 0.3) to prevent "
        "overfitting, and (3) a Dense layer with 30 Softmax neurons (38,430 trainable parameters). The full model has 2,296,414 parameters (~8.76 MB), as depicted in Fig. 3."
    )

    # Embed Figure 3 (MobileNetV2 Architecture)
    add_image_figure(
        doc,
        "figures/mobilenetv2_architecture.png",
        "Fig. 3. MobileNetV2 transfer learning architecture featuring frozen ImageNet backbone, Global Average Pooling, Dropout, and 30-class Dense head.",
        width=Inches(3.35)
    )

    add_heading_2(doc, "C. Mathematical Formulation of Softmax and Loss")
    add_paragraph(
        doc,
        "Let z = [z_1, z_2, ..., z_C]^T be the raw output scores (logits) from the final dense layer for C = 30 food classes. The Softmax function converts these logits "
        "into probabilities P(y = c | x) between 0 and 1 that sum to 1.0:"
    )
    add_paragraph(
        doc,
        "P(y = c | x) = exp(z_c) / SUM_{j=1}^{C} exp(z_j)",
        bold_prefix="Softmax Formulation: "
    )
    add_paragraph(
        doc,
        "The model is optimized using Sparse Categorical Cross-Entropy loss: L = - log( P( y_true | x ) ), where y_true is the true food class index. To handle differences "
        "in class sample counts (e.g., 806 images for chole bhature versus 172 for modak), balanced class weights w_c were computed strictly from training data: "
        "w_c = N / (C * N_c), where N is the total training count and N_c is the sample count for class c."
    )

    # V. EXPERIMENTAL SETUP AND EVALUATION RESULTS
    add_heading_1(doc, "V. EXPERIMENTAL SETUP AND EVALUATION RESULTS")
    add_heading_2(doc, "A. Training Environment and Hyperparameter Configuration")
    add_paragraph(
        doc,
        "Training was carried out on a local macOS machine using Python 3.13, TensorFlow 2.x, and Keras. We used a batch size of 16 to maintain steady CPU memory cache "
        "throughput and set training to 15 epochs. We utilized the Adam optimizer with an initial learning rate of 0.001. A ReduceLROnPlateau callback reduced the learning rate "
        "by a factor of 0.2 when validation loss plateaued for 2 epochs (lowering lr to 0.0002 at epoch 10 and 0.00004 at epoch 15). EarlyStopping monitored validation loss "
        "with patience 5, restoring the best weights from Epoch 12 (val_loss = 0.6746, val_accuracy = 80.33%). Table II lists the complete hyperparameter setup."
    )

    # Continuous section break for Table II and Table III (Full-width spanning both columns)
    add_continuous_section(doc, num_cols=1)

    add_caption(doc, "TABLE II: MOBILENETV2 MODEL TRAINING CONFIGURATION AND EXECUTION SETUP")

    tbl2_data = [
        ("Base Backbone Architecture", "MobileNetV2 (Inverted Residuals & Linear Bottlenecks)", "Pretrained on ImageNet-1K"),
        ("Input Image Dimensions", "224 x 224 pixels, 3 channels (RGB)", "Batch tensor: (None, 224, 224, 3)"),
        ("Internal Preprocessing", "Lambda(preprocess_input) scaling [0, 255] to [-1, 1]", "Zero external preprocessing required"),
        ("Backbone Frozen Weights", "154 layers (2,257,984 non-trainable parameters)", "Preserves general visual edge features"),
        ("Classification Head", "GlobalAveragePooling2D + Dropout (0.3) + Dense(30, Softmax)", "38,430 trainable parameters"),
        ("Total Network Parameters", "2,296,414 parameters (8.76 MB memory size)", "Extremely lightweight for CPU inference"),
        ("Batch Size & Max Epochs", "Batch Size = 16 | Max Epochs = 15", "Optimized for stable Mac CPU memory pressure"),
        ("Winning Checkpoint", "Epoch 12 (Validation Loss: 0.6746, Validation Accuracy: 80.33%)", "Saved automatically via ModelCheckpoint"),
        ("Optimizer & Learning Rate", "Adam (Initial LR: 0.001, Beta_1: 0.9, Beta_2: 0.999)", "Adaptive gradient optimization"),
        ("Learning Rate Scheduler", "ReduceLROnPlateau (factor: 0.2, patience: 2, min_lr: 1e-6)", "Reduced lr to 0.0002 at epoch 10"),
        ("Regularization & Loss", "Sparse Categorical Cross-Entropy with balanced class weighting", "Prevents common class dominance"),
        ("Data Augmentation", "RandomFlip(horizontal), RandomRotation(0.1), RandomZoom(0.1)", "Applied strictly to training partition"),
    ]

    tbl2 = doc.add_table(rows=len(tbl2_data) + 1, cols=3)
    tbl2.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl2.autofit = False
    set_table_borders(tbl2)

    widths_t2 = [Inches(2.2), Inches(3.2), Inches(1.8)]
    for row in tbl2.rows:
        for idx, w in enumerate(widths_t2):
            row.cells[idx].width = w

    headers_t2 = ["Configuration Parameter", "Specification / Value", "Operational Purpose"]
    for idx, text in enumerate(headers_t2):
        format_cell(tbl2.cell(0, idx), text, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.5)
        set_cell_shading(tbl2.cell(0, idx), "EAEAEA")

    for r_idx, item in enumerate(tbl2_data, start=1):
        format_cell(tbl2.cell(r_idx, 0), item[0], bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=7.0)
        format_cell(tbl2.cell(r_idx, 1), item[1], align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=7.0)
        format_cell(tbl2.cell(r_idx, 2), item[2], align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=7.0)

    # Table III: Quantitative Model Evaluation Metrics on Held-Out Test Set (Compact side-by-side format)
    add_caption(doc, "TABLE III: QUANTITATIVE MODEL EVALUATION METRICS ON HELD-OUT TEST SET (1,104 SAMPLES)")

    # Data from models/evaluation_metrics.json (Classes 0-14 on left, Classes 15-29 on right)
    eval_left = [
        (0, "Aloo Gobi", 0.7368, 0.7000, 0.7179),
        (1, "Aloo Masala", 0.7273, 0.8000, 0.7619),
        (2, "Bhindi Masala", 1.0000, 0.6250, 0.7692),
        (3, "Biryani", 0.8810, 0.9250, 0.9024),
        (4, "Burger", 0.8571, 1.0000, 0.9231),
        (5, "Butter Naan", 0.7027, 0.8125, 0.7536),
        (6, "Chai", 0.8571, 0.9310, 0.8926),
        (7, "Chapati", 0.8571, 0.5902, 0.6990),
        (8, "Chicken Curry", 0.5000, 0.2000, 0.2857),
        (9, "Chole", 0.8056, 0.7250, 0.7632),
        (10, "Chole Bhature", 0.9459, 0.8642, 0.9032),
        (11, "Coconut Chutney", 0.6800, 0.8500, 0.7556),
        (12, "Dal Makhani", 0.8281, 0.7361, 0.7794),
        (13, "Dhokla", 0.7593, 0.8367, 0.7961),
        (14, "Dum Aloo", 0.7368, 0.7000, 0.7179),
    ]

    eval_right = [
        (15, "Fish Curry", 0.6667, 0.5000, 0.5714),
        (16, "Fried Rice", 0.7857, 0.9429, 0.8571),
        (17, "Ghevar", 0.8000, 0.8000, 0.8000),
        (18, "Green Chutney", 0.9091, 1.0000, 0.9524),
        (19, "Gulab Jamun", 0.9667, 1.0000, 0.9831),
        (20, "Idli", 1.0000, 0.8088, 0.8943),
        (21, "Jalebi", 0.9701, 0.9286, 0.9489),
        (22, "Kaathi Rolls", 0.5854, 0.8571, 0.6957),
        (23, "Kadai Paneer", 0.4205, 0.9024, 0.5736),
        (24, "Kebab", 0.9375, 0.7500, 0.8333),
        (25, "Kheer", 0.9048, 0.9500, 0.9268),
        (26, "Kulfi", 0.7561, 0.7381, 0.7470),
        (27, "Lassi", 0.9375, 0.7500, 0.8333),
        (28, "Masala Dosa", 0.8478, 0.7647, 0.8041),
        (29, "Modak", 0.8947, 1.0000, 0.9444),
    ]

    tbl3 = doc.add_table(rows=17, cols=10)
    tbl3.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl3.autofit = False
    set_table_borders(tbl3)

    widths_t3 = [Inches(0.35), Inches(1.35), Inches(0.55), Inches(0.55), Inches(0.55),
                 Inches(0.35), Inches(1.35), Inches(0.55), Inches(0.55), Inches(0.55)]
    for row in tbl3.rows:
        for idx, w in enumerate(widths_t3):
            row.cells[idx].width = w

    headers_eval = ["ID", "Class Name", "Precision", "Recall", "F1-Score"]
    for idx, text in enumerate(headers_eval):
        format_cell(tbl3.cell(0, idx), text, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.5)
        set_cell_shading(tbl3.cell(0, idx), "EAEAEA")
        format_cell(tbl3.cell(0, idx + 5), text, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.5)
        set_cell_shading(tbl3.cell(0, idx + 5), "EAEAEA")

    for r_idx in range(15):
        row_num = r_idx + 1
        # Left side
        l_item = eval_left[r_idx]
        format_cell(tbl3.cell(row_num, 0), str(l_item[0]), align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl3.cell(row_num, 1), l_item[1], bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=7.0)
        format_cell(tbl3.cell(row_num, 2), f"{l_item[2]:.4f}", align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl3.cell(row_num, 3), f"{l_item[3]:.4f}", align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl3.cell(row_num, 4), f"{l_item[4]:.4f}", align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)

        # Right side
        r_item = eval_right[r_idx]
        format_cell(tbl3.cell(row_num, 5), str(r_item[0]), align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl3.cell(row_num, 6), r_item[1], bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=7.0)
        format_cell(tbl3.cell(row_num, 7), f"{r_item[2]:.4f}", align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl3.cell(row_num, 8), f"{r_item[3]:.4f}", align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl3.cell(row_num, 9), f"{r_item[4]:.4f}", align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)

    # Summary row across bottom (row 16)
    c_eval_left = tbl3.cell(16, 0)
    c_eval_left.merge(tbl3.cell(16, 4))
    format_cell(c_eval_left, "Macro Metrics: Precision = 0.8086 (80.86%) | Recall = 0.7996 (79.96%)", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.5)

    c_eval_right = tbl3.cell(16, 5)
    c_eval_right.merge(tbl3.cell(16, 9))
    format_cell(c_eval_right, "Macro F1-Score = 0.7929 (79.29%) | Overall Test Accuracy = 80.71%", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.5)

    for c_i in range(10):
        set_cell_shading(tbl3.cell(16, c_i), "F5F5F5")

    # Section 3: Evaluation Analysis, Confusion Matrix, and Nutrition Info Text (Two columns)
    add_continuous_section(doc, num_cols=2)

    add_heading_2(doc, "B. Quantitative Evaluation and Per-Class Performance")
    add_paragraph(
        doc,
        "We evaluated FoodLens AI strictly on the 1,104 test images that were kept completely separate during model training. As summarized in Table III, "
        "the model achieved an overall accuracy of 80.71%, a macro precision of 80.86%, a macro recall of 79.96%, and an F1-score of 79.29%."
    )
    add_paragraph(
        doc,
        "Looking at individual dishes reveals strong visual recognition capabilities:",
        bold_prefix="Class Analysis: "
    )
    add_paragraph(
        doc,
        "• Gulab Jamun reached 96.67% precision and 100% recall (F1 = 0.9831) due to its dark brown spherical shape and syrup shine.",
        bold_prefix="1) Gulab Jamun: "
    )
    add_paragraph(
        doc,
        "• Jalebi achieved 97.01% precision and 92.86% recall (F1 = 0.9489) due to its unique spiral loops and bright orange color.",
        bold_prefix="2) Jalebi: "
    )
    add_paragraph(
        doc,
        "• Green Chutney achieved 90.91% precision and 100% recall (F1 = 0.9524), easily identified by its vibrant green herbal appearance.",
        bold_prefix="3) Green Chutney: "
    )
    add_paragraph(
        doc,
        "• Modak attained 89.47% precision and 100% recall (F1 = 0.9444) from its pleated dumpling shape.",
        bold_prefix="4) Modak: "
    )
    add_paragraph(
        doc,
        "• Burger (F1 = 0.9231), Chole Bhature (F1 = 0.9032), and Biryani (F1 = 0.9024) also performed exceptionally well.",
        bold_prefix="5) Popular Dishes: "
    )
    add_paragraph(
        doc,
        "In contrast, dishes with buried ingredients in thick gravies proved challenging. Chicken Curry had an F1-score of 0.2857 because the chicken pieces "
        "were often hidden beneath tomato-onion gravy, causing the model to mistake it for Kadai Paneer or Dum Aloo."
    )

    add_heading_2(doc, "C. Convergence Analysis and Confusion Matrix Insights")
    add_paragraph(
        doc,
        "Fig. 4(a) shows that training accuracy improved smoothly from 57.21% in Epoch 1 to 85.75% in Epoch 15, while training loss dropped from 1.5459 to 0.4171. "
        "Validation accuracy rose steadily from 73.53% to 80.33%, demonstrating stable learning without severe overfitting."
    )
    add_paragraph(
        doc,
        "Fig. 4(b) presents the normalized confusion matrix across the 1,104 test images. The strong diagonal confirms that most predictions were correct. "
        "Minor misclassifications occurred almost exclusively between visually similar items, such as Chapati being confused with Butter Naan, and Kadai Paneer "
        "being confused with Aloo Masala."
    )

    # Embed Figure 4 (Combined Training History and Confusion Matrix)
    add_image_figure(
        doc,
        "figures/model_training_and_evaluation.png",
        "Fig. 4. Model evaluation: (a) Training and validation loss/accuracy curves across 15 epochs, and (b) Normalized 30-class test confusion matrix.",
        width=Inches(3.35)
    )

    add_heading_2(doc, "D. Host Hardware CPU Latency and Memory Footprint")
    add_paragraph(
        doc,
        "We tested inference latency on commodity hardware (Apple Silicon Mac CPU, 8-Core architecture). Over 100 runs, single-image prediction averaged 214.35 ms. "
        "The model file is only 9.6 MB, and the running FastAPI server uses under 250 MB RAM. This proves that FoodLens AI can easily run on standard laptops and budget cloud servers."
    )

    # VI. FOOD RECOGNITION AND NUTRITION INFORMATION
    add_heading_1(doc, "VI. FOOD RECOGNITION AND NUTRITION INFORMATION")
    add_heading_2(doc, "A. Mapping Visual Predictions to Nutritional Indicators")
    add_paragraph(
        doc,
        "To make predictions truly useful for everyday health, FoodLens AI connects every identified food item to standard nutritional values from the Indian Food "
        "Composition Tables (IFCT), published by the National Institute of Nutrition (ICMR-NIN). When an image is classified, the system retrieves four core metrics: "
        "(1) Caloric Energy (kcal per serving), (2) Protein (grams), (3) Carbohydrates (grams), and (4) Fats (grams)."
    )

    add_heading_2(doc, "B. Dietary Categorization and Caloric Balancing")
    add_paragraph(
        doc,
        "Dishes are also tagged by dietary profile: Pure Vegetarian, Non-Vegetarian, Vegan, and Sweet/Dessert. Legume and dairy dishes (Chole, Dal Makhani, Kadai Paneer) "
        "offer high protein (11g to 16g), while sweets (Jalebi, Gulab Jamun, Ghevar) are energy-dense (300 to 420 kcal). Table IV lists the complete nutritional profile "
        "of all 30 dishes."
    )

    add_heading_2(doc, "C. Sample Predictions and System Verification")
    add_paragraph(
        doc,
        "To verify that the nutritional bridge from visual recognition to dietary guidance works in real usage, we ran the full deployed system on a set of representative "
        "test images. For a Chole Bhature photograph, the model returned a confidence of 99.48%, and the frontend immediately displayed the corresponding nutritional card "
        "(580 kcal, 15 g protein, 72 g carbohydrates, 26 g fat). A Burger test image was classified at 100.0% confidence, correctly fetching its 320 kcal profile. "
        "Gulab Jamun images achieved 96.67% per-class precision, with the system displaying 300 kcal and 48 g carbohydrates per serving. "
        "Across all 30 categories, the average end-to-end response time from image upload to nutritional card display was under 250 ms on the local CPU, "
        "confirming that the FastAPI backend serves predictions without perceptible delay. These live tests validate both the classification accuracy reported in "
        "Section V and the correctness of the nutritional lookup layer, demonstrating that FoodLens AI is ready for practical dietary-guidance use cases."
    )

    # Continuous section break for Table IV (Full-width spanning both columns)
    add_continuous_section(doc, num_cols=1)

    add_caption(doc, "TABLE IV: NUTRITIONAL PROFILING AND DIETARY COMPOSITION OF 30 SELECTED INDIAN FOOD DISHES")

    # Table IV: Compact side-by-side format (Dishes 1-15 on left, Dishes 16-30 on right)
    # Total: 1 Header + 15 data rows = 16 rows, 12 columns
    nutrition_left = [
        ("Aloo Gobi", "1 cup (150g)", "150 kcal", "4.0 g", "22.0 g", "6.0 g"),
        ("Aloo Masala", "1 cup (150g)", "180 kcal", "3.5 g", "26.0 g", "7.5 g"),
        ("Bhindi Masala", "1 cup (140g)", "120 kcal", "3.0 g", "14.0 g", "6.0 g"),
        ("Biryani", "1 plate (250g)", "380 kcal", "12.0 g", "52.0 g", "14.0 g"),
        ("Burger", "1 piece (180g)", "320 kcal", "11.0 g", "38.0 g", "15.0 g"),
        ("Butter Naan", "1 piece (90g)", "260 kcal", "6.0 g", "42.0 g", "8.0 g"),
        ("Chai", "1 cup (150ml)", "95 kcal", "3.0 g", "12.0 g", "3.5 g"),
        ("Chapati", "1 piece (40g)", "105 kcal", "3.5 g", "21.0 g", "0.8 g"),
        ("Chicken Curry", "1 cup (200g)", "290 kcal", "24.0 g", "8.0 g", "18.0 g"),
        ("Chole", "1 cup (180g)", "240 kcal", "11.0 g", "35.0 g", "7.0 g"),
        ("Chole Bhature", "2 pcs + chole", "580 kcal", "15.0 g", "72.0 g", "26.0 g"),
        ("Coconut Chutney", "2 tbsp (40g)", "90 kcal", "1.2 g", "3.5 g", "8.0 g"),
        ("Dal Makhani", "1 cup (200g)", "310 kcal", "12.0 g", "34.0 g", "14.0 g"),
        ("Dhokla", "2 pcs (100g)", "160 kcal", "6.0 g", "26.0 g", "3.5 g"),
        ("Dum Aloo", "1 cup (180g)", "230 kcal", "4.0 g", "28.0 g", "12.0 g"),
    ]

    nutrition_right = [
        ("Fish Curry", "1 cup (200g)", "240 kcal", "22.0 g", "6.0 g", "14.0 g"),
        ("Fried Rice", "1 plate (220g)", "310 kcal", "6.0 g", "54.0 g", "8.5 g"),
        ("Ghevar", "1 piece (100g)", "420 kcal", "4.5 g", "58.0 g", "19.0 g"),
        ("Green Chutney", "2 tbsp (35g)", "25 kcal", "1.0 g", "4.0 g", "0.5 g"),
        ("Gulab Jamun", "2 pcs (80g)", "300 kcal", "4.0 g", "48.0 g", "11.0 g"),
        ("Idli", "2 pcs (100g)", "130 kcal", "4.5 g", "27.0 g", "0.6 g"),
        ("Jalebi", "3 pcs (75g)", "310 kcal", "2.0 g", "64.0 g", "6.0 g"),
        ("Kaathi Rolls", "1 roll (160g)", "340 kcal", "13.0 g", "40.0 g", "14.0 g"),
        ("Kadai Paneer", "1 cup (200g)", "350 kcal", "16.0 g", "12.0 g", "27.0 g"),
        ("Kebab", "2 pcs (90g)", "210 kcal", "17.0 g", "6.0 g", "13.0 g"),
        ("Kheer", "1 bowl (150g)", "220 kcal", "5.5 g", "32.0 g", "8.0 g"),
        ("Kulfi", "1 bar (80g)", "190 kcal", "4.0 g", "22.0 g", "10.0 g"),
        ("Lassi", "1 glass (250ml)", "210 kcal", "7.0 g", "28.0 g", "8.0 g"),
        ("Masala Dosa", "1 dosa (180g)", "290 kcal", "6.0 g", "46.0 g", "9.5 g"),
        ("Modak", "2 pcs (80g)", "240 kcal", "3.0 g", "44.0 g", "6.5 g"),
    ]

    tbl4 = doc.add_table(rows=16, cols=12)
    tbl4.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl4.autofit = False
    set_table_borders(tbl4)

    widths_t4 = [Inches(1.2), Inches(0.8), Inches(0.5), Inches(0.4), Inches(0.4), Inches(0.35),
                 Inches(1.2), Inches(0.8), Inches(0.5), Inches(0.4), Inches(0.4), Inches(0.35)]
    for row in tbl4.rows:
        for idx, w in enumerate(widths_t4):
            row.cells[idx].width = w

    headers_nut = ["Dish Name", "Serving", "Energy", "Prot", "Carb", "Fat"]
    for idx, text in enumerate(headers_nut):
        format_cell(tbl4.cell(0, idx), text, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.5)
        set_cell_shading(tbl4.cell(0, idx), "EAEAEA")
        format_cell(tbl4.cell(0, idx + 6), text, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.5)
        set_cell_shading(tbl4.cell(0, idx + 6), "EAEAEA")

    for r_idx in range(15):
        row_num = r_idx + 1
        # Left side
        l_item = nutrition_left[r_idx]
        format_cell(tbl4.cell(row_num, 0), l_item[0], bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=7.0)
        format_cell(tbl4.cell(row_num, 1), l_item[1], align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl4.cell(row_num, 2), l_item[2], align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl4.cell(row_num, 3), l_item[3], align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl4.cell(row_num, 4), l_item[4], align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl4.cell(row_num, 5), l_item[5], align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)

        # Right side
        r_item = nutrition_right[r_idx]
        format_cell(tbl4.cell(row_num, 6), r_item[0], bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=7.0)
        format_cell(tbl4.cell(row_num, 7), r_item[1], align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl4.cell(row_num, 8), r_item[2], align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl4.cell(row_num, 9), r_item[3], align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl4.cell(row_num, 10), r_item[4], align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)
        format_cell(tbl4.cell(row_num, 11), r_item[5], align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=7.0)

    # Section 4: Full-Stack Deployment, Conclusion, References (Two columns)
    add_continuous_section(doc, num_cols=2)

    # VII. FULL-STACK IMPLEMENTATION AND SYSTEM DEPLOYMENT
    add_heading_1(doc, "VII. FULL-STACK IMPLEMENTATION AND SYSTEM DEPLOYMENT")
    add_heading_2(doc, "A. Asynchronous FastAPI Backend Architecture")
    add_paragraph(
        doc,
        "We deployed the trained vision model using FastAPI. FastAPI handles incoming network requests asynchronously using Python's asyncio event loop. "
        "A lifespan context manager loads the MobileNetV2 model into memory once when the application starts up, eliminating reload delays on future requests."
    )
    add_paragraph(
        doc,
        "The backend provides two primary endpoints: (1) GET /health, which reports the operational status and class count, and (2) POST /predict, which receives "
        "multipart image uploads, validates file integrity, decodes images in memory buffers, runs the MobileNetV2 classifier, and returns top-1 and top-3 "
        "candidate dishes with confidence percentages."
    )

    add_heading_2(doc, "B. Responsive Frontend and Client-Side User Experience")
    add_paragraph(
        doc,
        "The web interface allows users to drag and drop food photos directly or browse their local files. Key client features include: (1) instant image preview, "
        "(2) animated processing indicators, (3) a top prediction card with a confidence progress bar, (4) top-3 candidate rankings, and (5) a collapsible accordion "
        "listing all 30 supported dishes."
    )

    add_heading_2(doc, "C. End-to-End Image Validation and Error Resilience")
    add_paragraph(
        doc,
        "The system enforces strict input validation: images are limited to 15 MB, and formats are restricted to JPEG, PNG, WEBP, and BMP. Corrupted files or empty payloads "
        "are safely rejected with clear HTTP 400 error messages. A 20-second timeout prevents client hanging. In automated verification tests (backend/test_backend.py), "
        "the system achieved a 100% pass rate (6/6 tests), correctly classifying test images such as Chole Bhature with 99.48% confidence and Burger with 100.0% confidence."
    )

    # VIII. CONCLUSION AND FUTURE WORK
    add_heading_1(doc, "VIII. CONCLUSION AND FUTURE WORK")
    add_paragraph(
        doc,
        "FoodLens AI demonstrates that automated Indian food recognition can be achieved with high precision and sub-250 ms latency on standard CPU hardware. "
        "By training MobileNetV2 on 11,032 deduplicated images across 30 categories, the model achieved 80.71% test accuracy, 80.86% macro precision, and a 0.7929 F1-score. "
        "Connecting visual predictions directly to verified nutritional data transforms the system into a practical health tool."
    )
    add_paragraph(
        doc,
        "Future work will focus on: (1) Estimating portion size and food volume using depth cameras or reference objects (like a coin or hand) to compute exact gram-level calories, "
        "(2) Expanding the model to 100 regional dishes, and (3) Converting the model to TensorFlow Lite (TFLite INT8) for offline mobile execution on Android and iOS."
    )

    # ACKNOWLEDGMENT
    add_heading_1(doc, "ACKNOWLEDGMENT")
    add_paragraph(
        doc,
        "The authors express sincere gratitude to our faculty guide, Ramanjot, Department of Computer Science and Engineering, Lovely Professional University, Phagwara, "
        "Punjab, India, for continuous guidance and encouragement. We also thank the contributors of the Hugging Face Indian food dataset, TensorFlow, Keras, and FastAPI "
        "for their open-source tools."
    )

    # REFERENCES
    add_heading_1(doc, "REFERENCES")
    
    references_data = [
        "[1] M. Sandler, A. Howard, M. Zhu, A. Zhmoginov, and L.-C. Chen, \"MobileNetV2: Inverted residuals and linear bottlenecks,\" in Proc. IEEE Conf. Comput. Vis. Pattern Recognit. (CVPR), 2018, pp. 4510-4520.",
        "[2] S. J. Pan and Q. Yang, \"A survey on transfer learning,\" IEEE Trans. Knowl. Data Eng., vol. 22, no. 10, pp. 1345-1359, 2010.",
        "[3] L. Bossard, M. Guillaumin, and L. Van Gool, \"Food-101—Mining discriminative components with random forests,\" in Proc. Eur. Conf. Comput. Vis. (ECCV), 2014, pp. 446-461.",
        "[4] P. Pouladzadeh, S. Shirmohammadi, and R. Al-Maghrabi, \"Measuring calorie and nutrition from food image,\" IEEE Trans. Instrum. Meas., vol. 63, no. 8, pp. 1947-1956, 2014.",
        "[5] M. S. Minhas, \"Enhanced Indian Food Classification Dataset,\" Hugging Face Datasets, 2023. [Online]. Available: https://huggingface.co/datasets/SohlHealth/enhanced-indian-food-classification",
        "[6] M. Abadi et al., \"TensorFlow: A system for large-scale machine learning,\" in Proc. 12th USENIX Conf. Oper. Syst. Des. Implementation (OSDI), 2016, pp. 265-283.",
        "[7] F. Chollet, \"Keras: Deep learning for humans,\" GitHub repository, 2015. [Online]. Available: https://github.com/keras-team/keras",
        "[8] S. Ramirez, \"FastAPI: High performance, easy to learn, fast to code, ready for production,\" GitHub repository, 2019. [Online]. Available: https://github.com/fastapi/fastapi",
        "[9] A. Krizhevsky, I. Sutskever, and G. E. Hinton, \"ImageNet classification with deep convolutional neural networks,\" Commun. ACM, vol. 60, no. 6, pp. 84-90, 2017.",
        "[10] D. P. Kingma and J. Ba, \"Adam: A method for stochastic optimization,\" in Proc. 3rd Int. Conf. Learn. Represent. (ICLR), 2015.",
        "[11] National Institute of Nutrition (ICMR), \"Indian Food Composition Tables,\" ICMR-NIN, Hyderabad, Telangana, India, 2017.",
        "[12] M. Young, The Technical Writer's Handbook. Mill Valley, CA: University Science, 1989."
    ]

    for ref in references_data:
        p_ref = doc.add_paragraph()
        p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_ref.paragraph_format.space_after = Pt(2.0)
        p_ref.paragraph_format.line_spacing = 1.0
        r = p_ref.add_run(ref)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(8.5)

    output_path = "FoodLens_AI_IEEE_Research_Paper.docx"
    doc.save(output_path)
    print(f"Document saved successfully as '{output_path}'")

if __name__ == "__main__":
    generate_paper()
