import os
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

# Register TrueType Arial for identical rendering to original resume
pdfmetrics.registerFont(TTFont('Arial', '/System/Library/Fonts/Supplemental/Arial.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Bold', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Italic', '/System/Library/Fonts/Supplemental/Arial Italic.ttf'))
pdfmetrics.registerFont(TTFont('Arial-BoldItalic', '/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf'))
registerFontFamily('Arial', normal='Arial', bold='Arial-Bold', italic='Arial-Italic', boldItalic='Arial-BoldItalic')

def build_pdf(filename):
    # A4 dimensions: 595.275 x 841.889 pt
    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        leftMargin=36,
        rightMargin=36,
        topMargin=26,
        bottomMargin=26
    )

    PRIMARY_COLOR = colors.HexColor('#1F3864') # Navy Blue
    LINK_COLOR = colors.HexColor('#0B57D0')    # Blue
    LINE_COLOR = colors.HexColor('#7F7F7F')    # Gray divider
    TEXT_COLOR = colors.HexColor('#000000')    # Black
    
    usable_width = 595.275 - 72 # 523.275 pt

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Arial-Bold',
        fontSize=18,
        leading=21,
        textColor=PRIMARY_COLOR,
        spaceAfter=3
    )

    contact_style = ParagraphStyle(
        'ContactText',
        parent=styles['Normal'],
        fontName='Arial',
        fontSize=9,
        leading=11.5,
        textColor=TEXT_COLOR
    )

    section_heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Normal'],
        fontName='Arial-Bold',
        fontSize=10.5,
        leading=12.5,
        textColor=PRIMARY_COLOR,
        spaceBefore=0,
        spaceAfter=0
    )

    item_title_style = ParagraphStyle(
        'ItemTitle',
        parent=styles['Normal'],
        fontName='Arial-Bold',
        fontSize=9.5,
        leading=11.5,
        textColor=PRIMARY_COLOR
    )

    item_date_style = ParagraphStyle(
        'ItemDate',
        parent=styles['Normal'],
        fontName='Arial-Italic',
        fontSize=9,
        leading=11.5,
        textColor=TEXT_COLOR,
        alignment=2 # Right align
    )

    bullet_style = ParagraphStyle(
        'BulletText',
        parent=styles['Normal'],
        fontName='Arial',
        fontSize=8.8,
        leading=11.1,
        textColor=TEXT_COLOR,
        leftIndent=13,
        firstLineIndent=-13,
        spaceAfter=1.2
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Arial',
        fontSize=9,
        leading=11.5,
        textColor=TEXT_COLOR
    )

    story = []

    # 1. Header: Name
    story.append(Paragraph("Tanuj Sindhu", title_style))

    # Contact table: 2 columns
    contact_data = [
        [
            Paragraph(
                '<b>LinkedIn:</b> <a href="https://www.linkedin.com/in/tanuj-sindhu" color="#0B57D0"><b><u>linkedin.com/in/tanuj-sindhu</u></b></a>',
                contact_style
            ),
            Paragraph(
                '<b>Email:</b> <a href="mailto:sandhutanuj93@gmail.com" color="#0B57D0"><b><u>sandhutanuj93@gmail.com</u></b></a>',
                ParagraphStyle('RightContact1', parent=contact_style, alignment=2)
            )
        ],
        [
            Paragraph(
                '<b>GitHub:</b> <a href="https://github.com/sandhutanuj2412-arch" color="#0B57D0"><b><u>github.com/sandhutanuj2412-arch</u></b></a>',
                contact_style
            ),
            Paragraph(
                '<b>Mobile:</b> +91-9654984247',
                ParagraphStyle('RightContact2', parent=contact_style, alignment=2)
            )
        ]
    ]
    contact_table = Table(contact_data, colWidths=[usable_width*0.56, usable_width*0.44])
    contact_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1),
        ('TOPPADDING', (0,0), (-1,-1), 1),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(contact_table)
    story.append(Spacer(1, 3))

    def add_section_header(title):
        return [
            Spacer(1, 3.5),
            Paragraph(title, section_heading_style),
            Spacer(1, 1.5),
            HRFlowable(width="100%", thickness=0.75, color=LINE_COLOR, spaceBefore=0, spaceAfter=3.5)
        ]

    # 2. SKILLS
    for elem in add_section_header("SKILLS"):
        story.append(elem)

    skills_data = [
        [
            Paragraph("<b>Programming Languages</b>", body_style),
            Paragraph("Python, Java, C++", body_style)
        ],
        [
            Paragraph("<b>AI &amp; Machine Learning</b>", body_style),
            Paragraph("NLP, Machine Learning, Deep Learning, Transformers, XLM-RoBERTa, PyTorch, TensorFlow, Scikit-learn", body_style)
        ],
        [
            Paragraph("<b>Backend &amp; APIs</b>", body_style),
            Paragraph("FastAPI, Spring Boot, REST APIs", body_style)
        ],
        [
            Paragraph("<b>Databases</b>", body_style),
            Paragraph("MySQL, PostgreSQL, MongoDB, SQL", body_style)
        ],
        [
            Paragraph("<b>Tools</b>", body_style),
            Paragraph("Git, GitHub", body_style)
        ]
    ]
    skills_table = Table(skills_data, colWidths=[140, usable_width - 140])
    skills_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1.1),
        ('TOPPADDING', (0,0), (-1,-1), 1.1),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(skills_table)

    # 3. PROJECTS
    for elem in add_section_header("PROJECTS"):
        story.append(elem)

    # Project 1: Ripple AI
    proj1_title = [
        [
            Paragraph(
                '<b>Ripple AI – Multitask NLP Analysis Platform | </b><a href="https://github.com/sandhutanuj2412-arch" color="#0B57D0"><b><u>GitHub</u></b></a>',
                item_title_style
            ),
            Paragraph("Mar'26", item_date_style)
        ]
    ]
    t1 = Table(proj1_title, colWidths=[usable_width - 60, 60])
    t1.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1.2),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(t1)

    proj1_bullets = [
        "&bull;&nbsp;&nbsp;Developed an NLP-powered platform for multilingual text analysis, supporting toxicity detection, sentiment analysis, and text categorization.",
        "&bull;&nbsp;&nbsp;Implemented a multitask transformer architecture using XLM-RoBERTa with dedicated classification heads for toxicity, sentiment, and category prediction.",
        "&bull;&nbsp;&nbsp;Developed FastAPI backend endpoints to integrate NLP models with the application and process text-analysis requests.",
        "&bull;&nbsp;&nbsp;Implemented a multi-version model registry with production and staging configurations to manage model checkpoints and controlled deployment.",
        "&bull;&nbsp;&nbsp;Evaluated model performance using precision, recall, F1-score, and confusion matrices to analyze classification errors.",
        "&bull;&nbsp;&nbsp;<b>Tech Stack Used:</b> Python, FastAPI, PyTorch, XLM-RoBERTa, NLP, Transformers, REST APIs"
    ]
    for b in proj1_bullets:
        story.append(Paragraph(b, bullet_style))
    story.append(Spacer(1, 2.5))

    # Project 2: KisanFlow
    proj2_title = [
        [
            Paragraph(
                '<b>KisanFlow – AI-Powered Agricultural Supply Chain | </b><a href="https://github.com/sandhutanuj2412-arch" color="#0B57D0"><b><u>GitHub</u></b></a>',
                item_title_style
            ),
            Paragraph("Sep'26", item_date_style)
        ]
    ]
    t2 = Table(proj2_title, colWidths=[usable_width - 60, 60])
    t2.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1.2),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(t2)

    proj2_bullets = [
        "&bull;&nbsp;&nbsp;Developed AI-driven demand forecasting and supply chain optimization models using historical orders, location, seasonality, price, and demand trends to predict regional 7/14-day requirements.",
        "&bull;&nbsp;&nbsp;Implemented price intelligence and wastage prediction algorithms to recommend optimal selling ranges and prioritize perishable produce by freshness, shelf life, demand, and transit time.",
        "&bull;&nbsp;&nbsp;Designed an intelligent supplier-matching engine using weighted ranking across price, distance, quantity, quality, and supplier reliability for bulk procurement.",
        "&bull;&nbsp;&nbsp;Integrated AI-powered recommendations with logistics decision-making pipelines, automating real-time operational actions including SELL NOW, HOLD, SOURCE, REDIRECT, and BUNDLE.",
        "&bull;&nbsp;&nbsp;<b>Tech Stack Used:</b> Python, Machine Learning, Scikit-learn, SQL, MySQL, REST APIs"
    ]
    for b in proj2_bullets:
        story.append(Paragraph(b, bullet_style))

    # 4. TRAINING
    for elem in add_section_header("TRAINING"):
        story.append(elem)

    train_title = [
        [
            Paragraph(
                '<b>UI/UX Design and Prototyping | LPU | </b><a href="https://drive.google.com/file/d/17d9Fx5x-x_3f_HdIRuoVlHcoEQwFIW2g/view?usp=sharing" color="#0B57D0"><b><u>Certificate</u></b></a>',
                item_title_style
            ),
            Paragraph("Jun'26 – Jul'26", item_date_style)
        ]
    ]
    tt = Table(train_title, colWidths=[usable_width - 80, 80])
    tt.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1.2),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(tt)

    train_bullets = [
        "&bull;&nbsp;&nbsp;Built a recharge and bill payment platform using Bootstrap for the front end, MySQL for the database and PHP for the backend.",
        "&bull;&nbsp;&nbsp;Developed and deployed a functional Android application using MIT App Inventor with core features for user interaction.",
        "&bull;&nbsp;&nbsp;Built and integrated APIs for communication between the frontend, backend and database to ensure smooth data flow.",
        "&bull;&nbsp;&nbsp;<b>Learnings:</b> Gained practical experience in front-end development, database integration and API-based data flow across a complete platform.",
        "&bull;&nbsp;&nbsp;<b>Tech Stack Used:</b> HTML, CSS, JavaScript, Bootstrap, MySQL, PHP, MIT App Inventor"
    ]
    for b in train_bullets:
        story.append(Paragraph(b, bullet_style))

    # 5. CERTIFICATES
    for elem in add_section_header("CERTIFICATES"):
        story.append(elem)

    certs_data = [
        [
            Paragraph('UI/UX Design and Prototyping for Web and Mobile Applications | CPE | <a href="https://drive.google.com/file/d/17d9Fx5x-x_3f_HdIRuoVlHcoEQwFIW2g/view?usp=sharing" color="#0B57D0"><b><u>Certificate</u></b></a>', body_style),
            Paragraph("Aug'26", item_date_style)
        ],
        [
            Paragraph('Oracle Data Platform 2025 Certified Foundations Associate | Oracle | <a href="https://drive.google.com/file/d/17d9Fx5x-x_3f_HdIRuoVlHcoEQwFIW2g/view?usp=sharing" color="#0B57D0"><b><u>Certificate</u></b></a>', body_style),
            Paragraph("Jun'26", item_date_style)
        ],
        [
            Paragraph('Oracle Cloud Infrastructure 2025 Certified AI Foundations Associate | Oracle | <a href="https://drive.google.com/file/d/17d9Fx5x-x_3f_HdIRuoVlHcoEQwFIW2g/view?usp=sharing" color="#0B57D0"><b><u>Certificate</u></b></a>', body_style),
            Paragraph("May'26", item_date_style)
        ]
    ]
    ct = Table(certs_data, colWidths=[usable_width - 60, 60])
    ct.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1.0),
        ('TOPPADDING', (0,0), (-1,-1), 1.0),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(ct)

    # 6. ACHIEVEMENTS
    for elem in add_section_header("ACHIEVEMENTS"):
        story.append(elem)

    ach1_title = [
        [
            Paragraph(
                '<b>Solved 300+ Problems on LeetCode | </b><a href="https://leetcode.com/u/guruJAAT/" color="#0B57D0"><b><u>Profile</u></b></a><b> | </b><a href="https://drive.google.com/file/d/1UJLpVTGuSTIVekvzQivwuk1Yjr1mxxSS/view?usp=sharing" color="#0B57D0"><b><u>Badge</u></b></a>',
                item_title_style
            ),
            Paragraph("Jun'26", item_date_style)
        ]
    ]
    at1 = Table(ach1_title, colWidths=[usable_width - 60, 60])
    at1.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1.0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(at1)
    story.append(Paragraph(
        "&bull;&nbsp;&nbsp;Strengthened problem-solving and Data Structures &amp; Algorithms skills by solving 300+ coding problems across core DSA topics.",
        bullet_style
    ))
    story.append(Spacer(1, 2))

    story.append(Paragraph("<b>Participated in College Campus Hackathon by Coding Blocks</b>", item_title_style))
    story.append(Spacer(1, 1))
    story.append(Paragraph(
        "&bull;&nbsp;&nbsp;Collaborated in a competitive hackathon environment to solve problem statements and apply software development skills.",
        bullet_style
    ))

    # 7. EDUCATION
    for elem in add_section_header("EDUCATION"):
        story.append(elem)

    edu_data = [
        [
            Paragraph("<b>Lovely Professional University</b>", item_title_style),
            Paragraph("Punjab, India", ParagraphStyle('EduLoc', parent=body_style, alignment=2))
        ],
        [
            Paragraph("<i>Bachelor of Technology – Computer Science and Engineering; </i><b><i>CGPA: 7.65</i></b>", body_style),
            Paragraph("<i>Aug'24 – Present</i>", item_date_style)
        ],
        [
            Paragraph("<b>Sidheshwar School</b>", item_title_style),
            Paragraph("Gurugram, Haryana", ParagraphStyle('EduLoc', parent=body_style, alignment=2))
        ],
        [
            Paragraph("<i>Intermediate; </i><b><i>Percentage: 78</i></b>", body_style),
            Paragraph("<i>Apr'22 – Mar'23</i>", item_date_style)
        ],
        [
            Paragraph("<b>Sidheshwar School</b>", item_title_style),
            Paragraph("Gurugram, Haryana", ParagraphStyle('EduLoc', parent=body_style, alignment=2))
        ],
        [
            Paragraph("<i>Matriculation; </i><b><i>Percentage: 80</i></b>", body_style),
            Paragraph("<i>Apr'19 – Mar'20</i>", item_date_style)
        ]
    ]
    et = Table(edu_data, colWidths=[usable_width - 120, 120])
    et.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1.0),
        ('TOPPADDING', (0,0), (-1,-1), 1.0),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(et)

    doc.build(story)
    print(f"PDF built successfully: {filename}")

if __name__ == "__main__":
    out_path = "Elip_Application/Tanuj_Sindhu_Resume.pdf"
    build_pdf(out_path)
