import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

def create_resume_docx(output_path):
    doc = docx.Document()
    
    # Page setup - A4 with 0.5 inch (36 pt) margins
    section = doc.sections[0]
    section.page_width = Inches(8.27)  # A4 width
    section.page_height = Inches(11.69) # A4 height
    section.left_margin = Inches(0.5)
    section.right_margin = Inches(0.5)
    section.top_margin = Inches(0.38)
    section.bottomMargin = Inches(0.38)

    # Styling constants
    PRIMARY_RGB = RGBColor(0x1F, 0x38, 0x64) # Navy Blue
    LINK_RGB = RGBColor(0x0B, 0x57, 0xD0)    # Blue
    TEXT_RGB = RGBColor(0x00, 0x00, 0x00)    # Black
    FONT_FAMILY = "Arial"

    # Set normal style font
    normal_style = doc.styles['Normal']
    normal_style.font.name = FONT_FAMILY
    normal_style.font.size = Pt(9)
    normal_style.font.color.rgb = TEXT_RGB

    def add_hyperlink(paragraph, url, text, color="0B57D0", underline=True, bold=False, italic=False):
        part = paragraph.part
        r_id = part.relate_to(url, docx.opc.constants.RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
        hyperlink = OxmlElement('w:hyperlink')
        hyperlink.set(qn('r:id'), r_id)
        
        new_run = OxmlElement('w:r')
        rPr = OxmlElement('w:rPr')
        
        rFonts = OxmlElement('w:rFonts')
        rFonts.set(qn('w:ascii'), FONT_FAMILY)
        rFonts.set(qn('w:hAnsi'), FONT_FAMILY)
        rPr.append(rFonts)
        
        sz = OxmlElement('w:sz')
        sz.set(qn('w:val'), '18') # 9pt = 18 half-pts
        rPr.append(sz)
        
        if color:
            c = OxmlElement('w:color')
            c.set(qn('w:val'), color)
            rPr.append(c)
        if underline:
            u = OxmlElement('w:u')
            u.set(qn('w:val'), 'single')
            rPr.append(u)
        if bold:
            b = OxmlElement('w:b')
            rPr.append(b)
        if italic:
            i = OxmlElement('w:i')
            rPr.append(i)
            
        new_run.append(rPr)
        text_node = OxmlElement('w:t')
        text_node.text = text
        new_run.append(text_node)
        hyperlink.append(new_run)
        paragraph._p.append(hyperlink)

    def set_cell_margins(cell, top=20, bottom=20, left=0, right=0):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = OxmlElement('w:tcMar')
        for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
            node = OxmlElement(f'w:{m}')
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)

    # 1. Header: Name
    p_name = doc.add_paragraph()
    p_name.paragraph_format.space_before = Pt(0)
    p_name.paragraph_format.space_after = Pt(2)
    p_name.paragraph_format.line_spacing = 1.0
    r_name = p_name.add_run("Tanuj Sindhu")
    r_name.font.size = Pt(18)
    r_name.font.bold = True
    r_name.font.color.rgb = PRIMARY_RGB

    # Contact table: 2 columns
    tbl_contact = doc.add_table(rows=2, cols=2)
    tbl_contact.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_contact.autofit = False
    
    # 7.27 inches total width
    col_widths = [Inches(4.1), Inches(3.17)]
    for row in tbl_contact.rows:
        for idx, width in enumerate(col_widths):
            row.cells[idx].width = width
            set_cell_margins(row.cells[idx], top=10, bottom=10, left=0, right=0)

    # Row 0
    p00 = tbl_contact.rows[0].cells[0].paragraphs[0]
    p00.paragraph_format.space_before = Pt(0)
    p00.paragraph_format.space_after = Pt(1)
    p00.paragraph_format.line_spacing = 1.05
    r = p00.add_run("LinkedIn: ")
    r.bold = True
    add_hyperlink(p00, "https://www.linkedin.com/in/tanuj-sindhu", "linkedin.com/in/tanuj-sindhu", bold=True)

    p01 = tbl_contact.rows[0].cells[1].paragraphs[0]
    p01.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p01.paragraph_format.space_before = Pt(0)
    p01.paragraph_format.space_after = Pt(1)
    p01.paragraph_format.line_spacing = 1.05
    r = p01.add_run("Email: ")
    r.bold = True
    add_hyperlink(p01, "mailto:sandhutanuj93@gmail.com", "sandhutanuj93@gmail.com", bold=True)

    # Row 1
    p10 = tbl_contact.rows[1].cells[0].paragraphs[0]
    p10.paragraph_format.space_before = Pt(0)
    p10.paragraph_format.space_after = Pt(1)
    p10.paragraph_format.line_spacing = 1.05
    r = p10.add_run("GitHub: ")
    r.bold = True
    add_hyperlink(p10, "https://github.com/sandhutanuj2412-arch", "github.com/sandhutanuj2412-arch", bold=True)

    p11 = tbl_contact.rows[1].cells[1].paragraphs[0]
    p11.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p11.paragraph_format.space_before = Pt(0)
    p11.paragraph_format.space_after = Pt(1)
    p11.paragraph_format.line_spacing = 1.05
    r = p11.add_run("Mobile: ")
    r.bold = True
    r2 = p11.add_run("+91-9654984247")

    def add_section_header(title):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(5)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(title)
        r.font.size = Pt(10.5)
        r.font.bold = True
        r.font.color.rgb = PRIMARY_RGB
        
        # Bottom border
        pPr = p._p.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '6') # 0.75 pt
        bottom.set(qn('w:space'), '2')
        bottom.set(qn('w:color'), '7F7F7F')
        pBdr.append(bottom)
        pPr.append(pBdr)

    def add_bullet_point(text, bold_prefix=None, space_after=1.5):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.2)
        p.paragraph_format.first_line_indent = Inches(-0.2)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.1
        
        r_bullet = p.add_run("•  ")
        r_bullet.font.size = Pt(9)
        
        if bold_prefix:
            r_pre = p.add_run(bold_prefix)
            r_pre.bold = True
            r_pre.font.size = Pt(9)
            
        r_txt = p.add_run(text)
        r_txt.font.size = Pt(9)

    # 2. SKILLS
    add_section_header("SKILLS")
    tbl_skills = doc.add_table(rows=5, cols=2)
    tbl_skills.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_skills.autofit = False
    col_w_skills = [Inches(1.85), Inches(5.42)]
    
    skills_rows = [
        ("Programming Languages", "Python, Java, C++"),
        ("AI & Machine Learning", "NLP, Machine Learning, Deep Learning, Transformers, XLM-RoBERTa, PyTorch, TensorFlow, Scikit-learn"),
        ("Backend & APIs", "FastAPI, Spring Boot, REST APIs"),
        ("Databases", "MySQL, PostgreSQL, MongoDB, SQL"),
        ("Tools", "Git, GitHub")
    ]
    
    for idx, (cat, vals) in enumerate(skills_rows):
        row = tbl_skills.rows[idx]
        row.cells[0].width = col_w_skills[0]
        row.cells[1].width = col_w_skills[1]
        set_cell_margins(row.cells[0], top=12, bottom=12, left=0, right=0)
        set_cell_margins(row.cells[1], top=12, bottom=12, left=0, right=0)
        
        p_c = row.cells[0].paragraphs[0]
        p_c.paragraph_format.space_before = Pt(0)
        p_c.paragraph_format.space_after = Pt(1.5)
        p_c.paragraph_format.line_spacing = 1.05
        rc = p_c.add_run(cat)
        rc.bold = True
        rc.font.size = Pt(9)
        
        p_v = row.cells[1].paragraphs[0]
        p_v.paragraph_format.space_before = Pt(0)
        p_v.paragraph_format.space_after = Pt(1.5)
        p_v.paragraph_format.line_spacing = 1.05
        rv = p_v.add_run(vals)
        rv.font.size = Pt(9)

    # 3. PROJECTS
    add_section_header("PROJECTS")
    
    # Project 1: Ripple AI
    tbl_p1 = doc.add_table(rows=1, cols=2)
    tbl_p1.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_p1.rows[0].cells[0].width = Inches(6.2)
    tbl_p1.rows[0].cells[1].width = Inches(1.07)
    set_cell_margins(tbl_p1.rows[0].cells[0], top=15, bottom=15, left=0, right=0)
    set_cell_margins(tbl_p1.rows[0].cells[1], top=15, bottom=15, left=0, right=0)
    
    p_p1_left = tbl_p1.rows[0].cells[0].paragraphs[0]
    p_p1_left.paragraph_format.space_before = Pt(0)
    p_p1_left.paragraph_format.space_after = Pt(1.5)
    r1 = p_p1_left.add_run("Ripple AI – Multitask NLP Analysis Platform | ")
    r1.bold = True
    r1.font.size = Pt(9.5)
    r1.font.color.rgb = PRIMARY_RGB
    add_hyperlink(p_p1_left, "https://github.com/sandhutanuj2412-arch", "GitHub", bold=True)
    
    p_p1_right = tbl_p1.rows[0].cells[1].paragraphs[0]
    p_p1_right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_p1_right.paragraph_format.space_before = Pt(0)
    p_p1_right.paragraph_format.space_after = Pt(1.5)
    r_date1 = p_p1_right.add_run("Mar'26")
    r_date1.italic = True
    r_date1.font.size = Pt(9)

    add_bullet_point("Developed an NLP-powered platform for multilingual text analysis, supporting toxicity detection, sentiment analysis, and text categorization.")
    add_bullet_point("Implemented a multitask transformer architecture using XLM-RoBERTa with dedicated classification heads for toxicity, sentiment, and category prediction.")
    add_bullet_point("Developed FastAPI backend endpoints to integrate NLP models with the application and process text-analysis requests.")
    add_bullet_point("Implemented a multi-version model registry with production and staging configurations to manage model checkpoints and controlled deployment.")
    add_bullet_point("Evaluated model performance using precision, recall, F1-score, and confusion matrices to analyze classification errors.")
    add_bullet_point("Python, FastAPI, PyTorch, XLM-RoBERTa, NLP, Transformers, REST APIs", bold_prefix="Tech Stack Used: ", space_after=3.5)

    # Project 2: KisanFlow
    tbl_p2 = doc.add_table(rows=1, cols=2)
    tbl_p2.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_p2.rows[0].cells[0].width = Inches(6.2)
    tbl_p2.rows[0].cells[1].width = Inches(1.07)
    set_cell_margins(tbl_p2.rows[0].cells[0], top=15, bottom=15, left=0, right=0)
    set_cell_margins(tbl_p2.rows[0].cells[1], top=15, bottom=15, left=0, right=0)
    
    p_p2_left = tbl_p2.rows[0].cells[0].paragraphs[0]
    p_p2_left.paragraph_format.space_before = Pt(0)
    p_p2_left.paragraph_format.space_after = Pt(1.5)
    r2 = p_p2_left.add_run("KisanFlow – AI-Powered Agricultural Supply Chain | ")
    r2.bold = True
    r2.font.size = Pt(9.5)
    r2.font.color.rgb = PRIMARY_RGB
    add_hyperlink(p_p2_left, "https://github.com/sandhutanuj2412-arch", "GitHub", bold=True)
    
    p_p2_right = tbl_p2.rows[0].cells[1].paragraphs[0]
    p_p2_right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_p2_right.paragraph_format.space_before = Pt(0)
    p_p2_right.paragraph_format.space_after = Pt(1.5)
    r_date2 = p_p2_right.add_run("Sep'26")
    r_date2.italic = True
    r_date2.font.size = Pt(9)

    add_bullet_point("Developed AI-driven demand forecasting and supply chain optimization models using historical orders, location, seasonality, price, and demand trends to predict regional 7/14-day requirements.")
    add_bullet_point("Implemented price intelligence and wastage prediction algorithms to recommend optimal selling ranges and prioritize perishable produce by freshness, shelf life, demand, and transit time.")
    add_bullet_point("Designed an intelligent supplier-matching engine using weighted ranking across price, distance, quantity, quality, and supplier reliability for bulk procurement.")
    add_bullet_point("Integrated AI-powered recommendations with logistics decision-making pipelines, automating real-time operational actions including SELL NOW, HOLD, SOURCE, REDIRECT, and BUNDLE.")
    add_bullet_point("Python, Machine Learning, Scikit-learn, SQL, MySQL, REST APIs", bold_prefix="Tech Stack Used: ", space_after=3.5)

    # 4. TRAINING
    add_section_header("TRAINING")
    tbl_tr = doc.add_table(rows=1, cols=2)
    tbl_tr.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_tr.rows[0].cells[0].width = Inches(5.8)
    tbl_tr.rows[0].cells[1].width = Inches(1.47)
    set_cell_margins(tbl_tr.rows[0].cells[0], top=15, bottom=15, left=0, right=0)
    set_cell_margins(tbl_tr.rows[0].cells[1], top=15, bottom=15, left=0, right=0)
    
    p_tr_left = tbl_tr.rows[0].cells[0].paragraphs[0]
    p_tr_left.paragraph_format.space_before = Pt(0)
    p_tr_left.paragraph_format.space_after = Pt(1.5)
    r_tr = p_tr_left.add_run("UI/UX Design and Prototyping | LPU | ")
    r_tr.bold = True
    r_tr.font.size = Pt(9.5)
    r_tr.font.color.rgb = PRIMARY_RGB
    add_hyperlink(p_tr_left, "https://drive.google.com/file/d/17d9Fx5x-x_3f_HdIRuoVlHcoEQwFIW2g/view?usp=sharing", "Certificate", bold=True)
    
    p_tr_right = tbl_tr.rows[0].cells[1].paragraphs[0]
    p_tr_right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_tr_right.paragraph_format.space_before = Pt(0)
    p_tr_right.paragraph_format.space_after = Pt(1.5)
    r_datetr = p_tr_right.add_run("Jun'26 – Jul'26")
    r_datetr.italic = True
    r_datetr.font.size = Pt(9)

    add_bullet_point("Built a recharge and bill payment platform using Bootstrap for the front end, MySQL for the database and PHP for the backend.")
    add_bullet_point("Developed and deployed a functional Android application using MIT App Inventor with core features for user interaction.")
    add_bullet_point("Built and integrated APIs for communication between the frontend, backend and database to ensure smooth data flow.")
    add_bullet_point("Gained practical experience in front-end development, database integration and API-based data flow across a complete platform.", bold_prefix="Learnings: ")
    add_bullet_point("HTML, CSS, JavaScript, Bootstrap, MySQL, PHP, MIT App Inventor", bold_prefix="Tech Stack Used: ", space_after=2)

    # 5. CERTIFICATES
    add_section_header("CERTIFICATES")
    certs_data = [
        ("UI/UX Design and Prototyping for Web and Mobile Applications | CPE | ", "https://drive.google.com/file/d/17d9Fx5x-x_3f_HdIRuoVlHcoEQwFIW2g/view?usp=sharing", "Aug'26"),
        ("Oracle Data Platform 2025 Certified Foundations Associate | Oracle | ", "https://drive.google.com/file/d/17d9Fx5x-x_3f_HdIRuoVlHcoEQwFIW2g/view?usp=sharing", "Jun'26"),
        ("Oracle Cloud Infrastructure 2025 Certified AI Foundations Associate | Oracle | ", "https://drive.google.com/file/d/17d9Fx5x-x_3f_HdIRuoVlHcoEQwFIW2g/view?usp=sharing", "May'26")
    ]
    tbl_cert = doc.add_table(rows=3, cols=2)
    tbl_cert.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, (label, url, dt) in enumerate(certs_data):
        row = tbl_cert.rows[idx]
        row.cells[0].width = Inches(6.2)
        row.cells[1].width = Inches(1.07)
        set_cell_margins(row.cells[0], top=10, bottom=10, left=0, right=0)
        set_cell_margins(row.cells[1], top=10, bottom=10, left=0, right=0)
        
        p_c_l = row.cells[0].paragraphs[0]
        p_c_l.paragraph_format.space_before = Pt(0)
        p_c_l.paragraph_format.space_after = Pt(1.5)
        p_c_l.paragraph_format.line_spacing = 1.05
        r_lbl = p_c_l.add_run(label)
        r_lbl.font.size = Pt(9)
        add_hyperlink(p_c_l, url, "Certificate", bold=True)
        
        p_c_r = row.cells[1].paragraphs[0]
        p_c_r.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_c_r.paragraph_format.space_before = Pt(0)
        p_c_r.paragraph_format.space_after = Pt(1.5)
        p_c_r.paragraph_format.line_spacing = 1.05
        r_dt = p_c_r.add_run(dt)
        r_dt.italic = True
        r_dt.font.size = Pt(9)

    # 6. ACHIEVEMENTS
    add_section_header("ACHIEVEMENTS")
    tbl_ach = doc.add_table(rows=1, cols=2)
    tbl_ach.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_ach.rows[0].cells[0].width = Inches(6.2)
    tbl_ach.rows[0].cells[1].width = Inches(1.07)
    set_cell_margins(tbl_ach.rows[0].cells[0], top=12, bottom=12, left=0, right=0)
    set_cell_margins(tbl_ach.rows[0].cells[1], top=12, bottom=12, left=0, right=0)
    
    p_ach_l = tbl_ach.rows[0].cells[0].paragraphs[0]
    p_ach_l.paragraph_format.space_before = Pt(0)
    p_ach_l.paragraph_format.space_after = Pt(1.5)
    r_ach1 = p_ach_l.add_run("Solved 300+ Problems on LeetCode | ")
    r_ach1.bold = True
    r_ach1.font.size = Pt(9.5)
    r_ach1.font.color.rgb = PRIMARY_RGB
    add_hyperlink(p_ach_l, "https://leetcode.com/u/guruJAAT/", "Profile", bold=True)
    r_sep = p_ach_l.add_run(" | ")
    r_sep.bold = True
    r_sep.font.size = Pt(9.5)
    r_sep.font.color.rgb = PRIMARY_RGB
    add_hyperlink(p_ach_l, "https://drive.google.com/file/d/1UJLpVTGuSTIVekvzQivwuk1Yjr1mxxSS/view?usp=sharing", "Badge", bold=True)
    
    p_ach_r = tbl_ach.rows[0].cells[1].paragraphs[0]
    p_ach_r.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_ach_r.paragraph_format.space_before = Pt(0)
    p_ach_r.paragraph_format.space_after = Pt(1.5)
    r_ach_dt = p_ach_r.add_run("Jun'26")
    r_ach_dt.italic = True
    r_ach_dt.font.size = Pt(9)

    add_bullet_point("Strengthened problem-solving and Data Structures & Algorithms skills by solving 300+ coding problems across core DSA topics.", space_after=2)

    p_hack = doc.add_paragraph()
    p_hack.paragraph_format.space_before = Pt(1.5)
    p_hack.paragraph_format.space_after = Pt(1.5)
    r_hk = p_hack.add_run("Participated in College Campus Hackathon by Coding Blocks")
    r_hk.bold = True
    r_hk.font.size = Pt(9.5)
    r_hk.font.color.rgb = PRIMARY_RGB

    add_bullet_point("Collaborated in a competitive hackathon environment to solve problem statements and apply software development skills.", space_after=2)

    # 7. EDUCATION
    add_section_header("EDUCATION")
    tbl_edu = doc.add_table(rows=6, cols=2)
    tbl_edu.alignment = WD_TABLE_ALIGNMENT.CENTER
    col_w_edu = [Inches(5.5), Inches(1.77)]
    
    edu_rows = [
        (("Lovely Professional University", True, False, PRIMARY_RGB, Pt(9.5)), ("Punjab, India", False, False, TEXT_RGB, Pt(9))),
        (("Bachelor of Technology – Computer Science and Engineering; CGPA: 7.65", False, True, TEXT_RGB, Pt(9)), ("Aug'24 – Present", False, True, TEXT_RGB, Pt(9))),
        (("Sidheshwar School", True, False, PRIMARY_RGB, Pt(9.5)), ("Gurugram, Haryana", False, False, TEXT_RGB, Pt(9))),
        (("Intermediate; Percentage: 78", False, True, TEXT_RGB, Pt(9)), ("Apr'22 – Mar'23", False, True, TEXT_RGB, Pt(9))),
        (("Sidheshwar School", True, False, PRIMARY_RGB, Pt(9.5)), ("Gurugram, Haryana", False, False, TEXT_RGB, Pt(9))),
        (("Matriculation; Percentage: 80", False, True, TEXT_RGB, Pt(9)), ("Apr'19 – Mar'20", False, True, TEXT_RGB, Pt(9)))
    ]
    
    for idx, (left_data, right_data) in enumerate(edu_rows):
        row = tbl_edu.rows[idx]
        row.cells[0].width = col_w_edu[0]
        row.cells[1].width = col_w_edu[1]
        set_cell_margins(row.cells[0], top=10, bottom=10, left=0, right=0)
        set_cell_margins(row.cells[1], top=10, bottom=10, left=0, right=0)
        
        p_l = row.cells[0].paragraphs[0]
        p_l.paragraph_format.space_before = Pt(0)
        p_l.paragraph_format.space_after = Pt(1)
        p_l.paragraph_format.line_spacing = 1.05
        
        # Check if contains CGPA or Percentage to bold it specifically
        text_l, bold_l, italic_l, color_l, sz_l = left_data
        if "CGPA: 7.65" in text_l:
            pfx = text_l.replace("CGPA: 7.65", "")
            r_pfx = p_l.add_run(pfx)
            r_pfx.italic = True
            r_pfx.font.size = sz_l
            r_sfx = p_l.add_run("CGPA: 7.65")
            r_sfx.bold = True
            r_sfx.italic = True
            r_sfx.font.size = sz_l
        elif "Percentage:" in text_l:
            parts = text_l.split("Percentage:")
            r_pfx = p_l.add_run(parts[0])
            r_pfx.italic = True
            r_pfx.font.size = sz_l
            r_sfx = p_l.add_run("Percentage:" + parts[1])
            r_sfx.bold = True
            r_sfx.italic = True
            r_sfx.font.size = sz_l
        else:
            r_l = p_l.add_run(text_l)
            r_l.bold = bold_l
            r_l.italic = italic_l
            r_l.font.size = sz_l
            r_l.font.color.rgb = color_l
            
        p_r = row.cells[1].paragraphs[0]
        p_r.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_r.paragraph_format.space_before = Pt(0)
        p_r.paragraph_format.space_after = Pt(1)
        p_r.paragraph_format.line_spacing = 1.05
        text_r, bold_r, italic_r, color_r, sz_r = right_data
        r_r = p_r.add_run(text_r)
        r_r.bold = bold_r
        r_r.italic = italic_r
        r_r.font.size = sz_r

    doc.save(output_path)
    print(f"DOCX created successfully at: {output_path}")

if __name__ == "__main__":
    out_docx = "Elip_Application/Tanuj_Sindhu_Resume.docx"
    create_resume_docx(out_docx)
