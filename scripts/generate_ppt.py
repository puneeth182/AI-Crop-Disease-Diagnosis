"""
PowerPoint Generator for AI-Driven Crop Disease Detection Presentation
Creates a visually appealing 14-slide PPT matching Toonify design style
Infosys Springboard Virtual Internship 6.0 - Puneeth Nakka
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

# Create presentation with 16:9 aspect ratio
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# Enhanced Color scheme (matching Toonify style - more visually appealing)
NAVY_BLUE = RGBColor(0x1a, 0x23, 0x4c)       # Dark navy for headers
DEEP_BLUE = RGBColor(0x2c, 0x3e, 0x50)       # Deep blue accent
LIGHT_BLUE = RGBColor(0x3a, 0x5f, 0x8a)      # Medium blue
ACCENT_BLUE = RGBColor(0x4a, 0x90, 0xd9)     # Bright accent blue
TEAL = RGBColor(0x00, 0x96, 0x88)            # Teal accent
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY = RGBColor(0xf8, 0xf9, 0xfa)      # Very light gray
SOFT_GRAY = RGBColor(0xe9, 0xec, 0xef)       # Soft gray for boxes
DARK_GRAY = RGBColor(0x2c, 0x3e, 0x50)       # Dark text
GREEN = RGBColor(0x27, 0xae, 0x60)           # Success green
ORANGE = RGBColor(0xf3, 0x9c, 0x12)          # Warning orange

def add_title_slide(prs, title, subtitle, additional_info=None):
    """Add a visually appealing title slide"""
    slide_layout = prs.slide_layouts[6]  # Blank layout
    slide = prs.slides.add_slide(slide_layout)
    
    # Background shape (navy blue with gradient effect using multiple shapes)
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY_BLUE
    bg.line.fill.background()
    
    # Decorative bottom accent bar
    accent_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, Inches(6.8), prs.slide_width, Inches(0.7)
    )
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = ACCENT_BLUE
    accent_bar.line.fill.background()
    
    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.2), Inches(12.333), Inches(1.8))
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(48)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    # Subtitle
    sub_box = slide.shapes.add_textbox(Inches(0.5), Inches(4.2), Inches(12.333), Inches(1.2))
    tf = sub_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = subtitle
    p.font.size = Pt(24)
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    # Additional info
    if additional_info:
        info_box = slide.shapes.add_textbox(Inches(0.5), Inches(5.5), Inches(12.333), Inches(1))
        tf = info_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = additional_info
        p.font.size = Pt(16)
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER
    
    return slide

def add_section_title_slide(prs, section_num, title):
    """Add a section title slide"""
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)
    
    # Background
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = WHITE
    bg.line.fill.background()
    
    # Left accent bar
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.3), prs.slide_height
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = ACCENT_BLUE
    accent.line.fill.background()
    
    # Section number
    num_box = slide.shapes.add_textbox(Inches(0.8), Inches(2.8), Inches(2), Inches(1.5))
    tf = num_box.text_frame
    p = tf.paragraphs[0]
    p.text = f"0{section_num}" if section_num < 10 else str(section_num)
    p.font.size = Pt(72)
    p.font.bold = True
    p.font.color.rgb = ACCENT_BLUE
    
    # Title
    title_box = slide.shapes.add_textbox(Inches(3), Inches(3), Inches(9.5), Inches(1.5))
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = NAVY_BLUE
    
    return slide

def add_content_slide(prs, title, content_items, has_right_panel=False, right_panel_items=None):
    """Add a content slide with rounded rectangle boxes"""
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)
    
    # White background
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = WHITE
    bg.line.fill.background()
    
    # Top accent line
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.08)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = ACCENT_BLUE
    accent.line.fill.background()
    
    # Title
    title_bar = slide.shapes.add_textbox(Inches(0.4), Inches(0.35), Inches(12.5), Inches(0.8))
    tf = title_bar.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(30)
    p.font.bold = True
    p.font.color.rgb = NAVY_BLUE
    
    if has_right_panel and right_panel_items:
        # Two-column layout with rounded boxes
        left_top = 1.25
        for i, (heading, text) in enumerate(content_items[:4]):
            # Rounded rectangle box
            box = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                Inches(0.3), Inches(left_top + i * 1.45),
                Inches(6.0), Inches(1.3)
            )
            box.fill.solid()
            box.fill.fore_color.rgb = SOFT_GRAY
            box.line.color.rgb = LIGHT_BLUE
            box.line.width = Pt(1.5)
            
            # Text
            text_box = slide.shapes.add_textbox(
                Inches(0.5), Inches(left_top + i * 1.45 + 0.12),
                Inches(5.6), Inches(1.1)
            )
            tf = text_box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = heading
            p.font.size = Pt(14)
            p.font.bold = True
            p.font.color.rgb = NAVY_BLUE
            
            p2 = tf.add_paragraph()
            p2.text = text
            p2.font.size = Pt(11)
            p2.font.color.rgb = DARK_GRAY
        
        # Right panel boxes
        right_top = 1.25
        for i, (heading, text) in enumerate(right_panel_items[:4]):
            box = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                Inches(6.6), Inches(right_top + i * 1.45),
                Inches(6.4), Inches(1.3)
            )
            box.fill.solid()
            box.fill.fore_color.rgb = SOFT_GRAY
            box.line.color.rgb = LIGHT_BLUE
            box.line.width = Pt(1.5)
            
            text_box = slide.shapes.add_textbox(
                Inches(6.8), Inches(right_top + i * 1.45 + 0.12),
                Inches(6.0), Inches(1.1)
            )
            tf = text_box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = heading
            p.font.size = Pt(14)
            p.font.bold = True
            p.font.color.rgb = NAVY_BLUE
            
            p2 = tf.add_paragraph()
            p2.text = text
            p2.font.size = Pt(11)
            p2.font.color.rgb = DARK_GRAY
    else:
        # Single column with styled bullets
        content_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.35), Inches(12.3), Inches(5.8))
        tf = content_box.text_frame
        tf.word_wrap = True
        
        for i, (heading, text) in enumerate(content_items):
            if i > 0:
                p = tf.add_paragraph()
            else:
                p = tf.paragraphs[0]
            p.text = f"● {heading}"
            p.font.size = Pt(18)
            p.font.bold = True
            p.font.color.rgb = NAVY_BLUE
            p.space_before = Pt(14)
            
            if text:
                p2 = tf.add_paragraph()
                p2.text = f"    {text}"
                p2.font.size = Pt(14)
                p2.font.color.rgb = DARK_GRAY
    
    return slide

def add_flow_slide(prs, title, steps):
    """Add a flow slide with 6 numbered step boxes"""
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)
    
    # Background
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = WHITE
    bg.line.fill.background()
    
    # Top accent
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.08)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = ACCENT_BLUE
    accent.line.fill.background()
    
    # Title
    title_bar = slide.shapes.add_textbox(Inches(0.4), Inches(0.35), Inches(12.5), Inches(0.8))
    tf = title_bar.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(30)
    p.font.bold = True
    p.font.color.rgb = NAVY_BLUE
    
    # Grid layout for steps
    cols = 3
    box_width = 4.0
    box_height = 2.5
    h_gap = 0.25
    v_gap = 0.35
    start_x = 0.35
    start_y = 1.25
    
    colors = [ACCENT_BLUE, TEAL, GREEN, ORANGE, LIGHT_BLUE, DEEP_BLUE]
    
    for i, (step_title, step_desc) in enumerate(steps[:6]):
        row = i // cols
        col = i % cols
        x = start_x + col * (box_width + h_gap)
        y = start_y + row * (box_height + v_gap)
        
        # Step box
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x), Inches(y),
            Inches(box_width), Inches(box_height)
        )
        box.fill.solid()
        box.fill.fore_color.rgb = SOFT_GRAY
        box.line.color.rgb = colors[i % len(colors)]
        box.line.width = Pt(2.5)
        
        # Step number circle
        circle = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(x + 0.12), Inches(y + 0.12),
            Inches(0.45), Inches(0.45)
        )
        circle.fill.solid()
        circle.fill.fore_color.rgb = colors[i % len(colors)]
        circle.line.fill.background()
        
        # Number in circle
        num_box = slide.shapes.add_textbox(
            Inches(x + 0.12), Inches(y + 0.15),
            Inches(0.45), Inches(0.4)
        )
        tf = num_box.text_frame
        p = tf.paragraphs[0]
        p.text = str(i + 1)
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER
        
        # Step title and description
        text_box = slide.shapes.add_textbox(
            Inches(x + 0.12), Inches(y + 0.65),
            Inches(box_width - 0.24), Inches(box_height - 0.8)
        )
        tf = text_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = step_title
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = NAVY_BLUE
        
        p2 = tf.add_paragraph()
        p2.text = step_desc
        p2.font.size = Pt(10)
        p2.font.color.rgb = DARK_GRAY
    
    return slide

def add_table_slide(prs, title, headers, rows, subtitle=None):
    """Add a slide with a styled table"""
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)
    
    # Background
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = WHITE
    bg.line.fill.background()
    
    # Top accent
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.08)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = ACCENT_BLUE
    accent.line.fill.background()
    
    # Title
    title_bar = slide.shapes.add_textbox(Inches(0.4), Inches(0.35), Inches(12.5), Inches(0.8))
    tf = title_bar.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(30)
    p.font.bold = True
    p.font.color.rgb = NAVY_BLUE
    
    # Optional subtitle
    table_top = 1.2
    if subtitle:
        sub_box = slide.shapes.add_textbox(Inches(0.4), Inches(1.05), Inches(12.5), Inches(0.4))
        tf = sub_box.text_frame
        p = tf.paragraphs[0]
        p.text = subtitle
        p.font.size = Pt(14)
        p.font.color.rgb = DARK_GRAY
        table_top = 1.5
    
    # Table
    num_cols = len(headers)
    num_rows = len(rows) + 1
    table_width = Inches(12.5)
    row_height = 0.45 if num_rows <= 6 else 0.38
    table_height = Inches(min(5.8, row_height * num_rows))
    
    table = slide.shapes.add_table(
        num_rows, num_cols,
        Inches(0.4), Inches(table_top),
        table_width, table_height
    ).table
    
    # Header row
    for i, header in enumerate(headers):
        cell = table.cell(0, i)
        cell.text = header
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY_BLUE
        para = cell.text_frame.paragraphs[0]
        para.font.bold = True
        para.font.color.rgb = WHITE
        para.font.size = Pt(13)
        para.alignment = PP_ALIGN.CENTER
    
    # Data rows
    for row_idx, row_data in enumerate(rows):
        for col_idx, cell_text in enumerate(row_data):
            cell = table.cell(row_idx + 1, col_idx)
            cell.text = str(cell_text)
            para = cell.text_frame.paragraphs[0]
            para.font.size = Pt(11)
            para.font.color.rgb = DARK_GRAY
            if row_idx % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = LIGHT_GRAY
    
    return slide

def add_thank_you_slide(prs):
    """Add a visually appealing thank you slide"""
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)
    
    # Navy background
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY_BLUE
    bg.line.fill.background()
    
    # Decorative accent bar at top
    accent_top = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.15)
    )
    accent_top.fill.solid()
    accent_top.fill.fore_color.rgb = ACCENT_BLUE
    accent_top.line.fill.background()
    
    # Thank You text
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.8), Inches(12.333), Inches(1.5))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = "Thank You!"
    p.font.size = Pt(64)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    # Project title
    sub_box = slide.shapes.add_textbox(Inches(0.5), Inches(3.4), Inches(12.333), Inches(1))
    tf = sub_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "AI-Driven Web Application for Automated Disease Detection"
    p.font.size = Pt(22)
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    p2 = tf.add_paragraph()
    p2.text = "in Rice and Pulse Crops"
    p2.font.size = Pt(22)
    p2.font.color.rgb = WHITE
    p2.alignment = PP_ALIGN.CENTER
    
    # Team info box
    team_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(3.5), Inches(4.6), Inches(6.333), Inches(1.1)
    )
    team_box.fill.solid()
    team_box.fill.fore_color.rgb = DEEP_BLUE
    team_box.line.fill.background()
    
    team_text = slide.shapes.add_textbox(Inches(3.5), Inches(4.7), Inches(6.333), Inches(1))
    tf = team_text.text_frame
    p = tf.paragraphs[0]
    p.text = "Puneeth Nakka | Infosys Springboard Batch 6.0"
    p.font.size = Pt(16)
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    p2 = tf.add_paragraph()
    p2.text = "Mentors: Sasank, Uttam Sir"
    p2.font.size = Pt(14)
    p2.font.color.rgb = WHITE
    p2.alignment = PP_ALIGN.CENTER
    
    # Tech stack
    tech_box = slide.shapes.add_textbox(Inches(0.5), Inches(5.9), Inches(12.333), Inches(0.6))
    tf = tech_box.text_frame
    p = tf.paragraphs[0]
    p.text = "Python  •  PyTorch  •  Streamlit  •  ResNet18  •  SQLite  •  bcrypt"
    p.font.size = Pt(14)
    p.font.color.rgb = ACCENT_BLUE
    p.alignment = PP_ALIGN.CENTER
    
    # Quote
    quote_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.6), Inches(12.333), Inches(0.7))
    tf = quote_box.text_frame
    p = tf.paragraphs[0]
    p.text = '"Empowering Farmers with AI for a Healthier Harvest"'
    p.font.size = Pt(15)
    p.font.italic = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    return slide

# ============== CREATE ALL 14 SLIDES ==============

print("Creating presentation slides...")

# Slide 0: Infosys Springboard Overview
add_title_slide(
    prs,
    "Infosys Springboard",
    "Virtual Internship 6.0 | AI & Deep Learning",
    "Batch: November 2025 | Duration: 8 Weeks | Intern: Puneeth Nakka"
)

# Slide 1: Introduction
add_content_slide(
    prs,
    "Introduction to AI-Driven Disease Detection",
    [
        ("Project Title", "AI-Driven Web Application for Automated Disease Detection in Rice and Pulse Crops"),
        ("Primary Objective", "Build an end-to-end, production-ready Streamlit web application using CNN to classify leaf diseases with high accuracy"),
        ("Key Features", "9 Disease Classes | Real-time Prediction | PDF Reports | AI Chatbot | Secure Authentication"),
        ("Target Users", "Farmers, Agricultural Extension Officers, Agronomists, Research Institutions"),
    ]
)

# Slide 2: Problem Statement
add_content_slide(
    prs,
    "Problem Statement & Challenges",
    [
        ("Time-Consuming", "Manual inspection requires expert knowledge and is slow"),
        ("Error-Prone", "Misidentification leads to incorrect treatments"),
        ("Limited Access", "Agricultural experts not always available in rural areas"),
        ("Hardware Limitations", "Model training challenges due to computational constraints"),
    ],
    has_right_panel=True,
    right_panel_items=[
        ("SOLID in Streamlit", "Maintaining clean architecture in Streamlit code"),
        ("Chatbot Knowledge", "Difficulty collecting domain-specific data for chatbot"),
        ("Class Imbalance", "Uneven distribution of disease images in dataset"),
        ("Our Solution", "AI-driven web app for instant, accurate disease detection"),
    ]
)

# Slide 3: Purpose of the Project
add_content_slide(
    prs,
    "Purpose of the Project",
    [
        ("Objective", "Create a smart, user-friendly web application for automatic disease identification in rice and pulse crops"),
        ("Goal 1", "Design robust CNN for multi-class classification (9 disease/healthy classes)"),
        ("Goal 2", "Implement secure authentication (bcrypt + SQLite) and session management"),
        ("Goal 3", "Provide real-time predictions with confidence scores and PDF reports"),
        ("Goal 4", "Follow SOLID principles with comprehensive testing (20+ pytest tests)"),
    ]
)

# Slide 4: Dataset Description
add_table_slide(
    prs,
    "Dataset Description & Image Preprocessing",
    ["#", "Class Name", "Crop Type"],
    [
        ["1", "Ascochyta Blight", "Pulse"],
        ["2", "Bacterial Leaf Blight", "Rice"],
        ["3", "Brown Spot", "Rice"],
        ["4", "Downy Mildew Leaf", "Rice"],
        ["5", "Healthy Rice Leaf", "Rice (Healthy)"],
        ["6", "Leafminer Leaf", "Rice"],
        ["7", "Leaf Scald", "Rice"],
        ["8", "Sheath Blight", "Rice"],
        ["9", "Powdery Mildew", "Pulse"],
    ],
    subtitle="300+ images | 224×224 pixels | ImageNet normalization | Data augmentation (flips, rotations, color jitter)"
)

# Slide 5: System Design and Flow
add_flow_slide(
    prs,
    "System Design and Flow",
    [
        ("User Authentication", "User logs in or registers using secure credentials (bcrypt hashing, SQLite)"),
        ("Image Upload", "User uploads leaf image from device (JPEG/PNG, max 5MB, validated)"),
        ("AI Processing", "Image preprocessed (224×224, normalized) and analyzed by CNN model"),
        ("Disease Classification", "Model predicts disease class with confidence score (threshold: 60%)"),
        ("Results Display", "Disease name, confidence bar, symptoms, and recommendations shown"),
        ("PDF Report", "User downloads comprehensive diagnosis report with management advice"),
    ]
)

# Slide 6: How Disease Detection Works
add_content_slide(
    prs,
    "How Disease Detection in Rice and Pulse Crops Works",
    [
        ("1. Image Acquisition", "User uploads clear leaf image (JPEG/PNG, max 5MB)"),
        ("2. Preprocessing", "Resize to 224×224, normalize using ImageNet statistics"),
        ("3. Feature Extraction", "CNN backbone extracts visual features (spots, lesions)"),
        ("4. Classification", "Fully connected layers map features to 9 classes"),
    ],
    has_right_panel=True,
    right_panel_items=[
        ("5. Confidence Scoring", "Softmax produces probabilities; threshold at 60%"),
        ("6. Result Presentation", "Disease name, confidence, symptoms, recommendations"),
        ("Processing Speed", "Real-time results in 50-100ms per image (CPU)"),
        ("Disease Info Database", "Detailed info loaded from Excel knowledge base"),
    ]
)

# Slide 7: Model Architecture
add_content_slide(
    prs,
    "Model Architecture & Training Approach",
    [
        ("Architecture", "Custom CNN (3 conv blocks: 32→64→128) + ResNet18 transfer learning"),
        ("Input/Output", "224×224×3 RGB input → 9-class classification output"),
        ("Training Config", "Adam optimizer (LR=0.0001), 30-75 epochs, batch size 32"),
        ("Regularization", "Dropout (0.5), ReduceLROnPlateau scheduler, early stopping"),
    ],
    has_right_panel=True,
    right_panel_items=[
        ("Data Split", "80/20 train/validation split with augmentation"),
        ("Loss Function", "CrossEntropyLoss with model checkpointing"),
        ("Metrics", "Accuracy, Precision, Recall evaluation"),
        ("Performance", "Inference: 50-100ms | Saved as best_model.pth"),
    ]
)

# Slide 8: Tools and Technologies
add_content_slide(
    prs,
    "Tools and Technologies Used",
    [
        ("Deep Learning", "PyTorch, torchvision, NumPy for model development"),
        ("Web Framework", "Streamlit with custom CSS for premium UI"),
        ("Database", "SQLite for user credentials, JSON for configurations"),
        ("Security", "bcrypt (12 rounds) password hashing, session management"),
    ],
    has_right_panel=True,
    right_panel_items=[
        ("Image Processing", "Pillow (PIL) for image manipulation"),
        ("PDF Generation", "ReportLab for diagnosis reports"),
        ("Testing", "pytest (20+ tests), hypothesis for property testing"),
        ("Architecture", "SOLID principles, DI, Repository & Presenter patterns"),
    ]
)

# Slide 9: Project Development Period
add_table_slide(
    prs,
    "Project Development Period (8 Weeks)",
    ["Week", "Phase", "Activities Completed"],
    [
        ["1-2", "Foundation", "300+ images collected, preprocessing pipeline implemented, augmentation tested"],
        ["3-4", "Model Dev", "CNN model designed, trained with Adam optimizer, best weights saved"],
        ["5-6", "App Dev", "Streamlit UI built with SOLID principles, authentication, PDF reports, chatbot"],
        ["7-8", "Final", "Presentation materials, comprehensive documentation, deployment ready"],
    ],
    subtitle="Start: 27-Nov-2025 | Prototype: 10-Dec-2025 | Mid-Review: 23-Dec-2025 | Final: 9-Jan-2026"
)

# Slide 10: Outcomes and Benefits
add_content_slide(
    prs,
    "Outcomes and Benefits",
    [
        ("✅ AI-Powered Detection", "CNN classifies 9 disease classes with confidence scores"),
        ("✅ Production-Ready App", "Streamlit platform with secure auth and PDF reports"),
        ("✅ SOLID Architecture", "Clean, maintainable, extensible codebase (20+ tests)"),
        ("✅ Deployment Ready", "Model optimizations, error handling, documentation"),
    ],
    has_right_panel=True,
    right_panel_items=[
        ("👨‍🌾 Farmers", "Quick identification, reduced crop losses, actionable advice"),
        ("📊 Data-Driven", "Confidence scores help prioritize actions"),
        ("☁️ Scalable", "Cloud-ready (AWS/GCP/Azure) for concurrent users"),
        ("🔧 Extensible", "Modular design for adding crops, diseases, features"),
    ]
)

# Slide 11: Deployment & UI
add_content_slide(
    prs,
    "Deployment Strategy & User Interface",
    [
        ("Local Deployment", "streamlit run app.py for development and testing"),
        ("Cloud Options", "Streamlit Cloud, Heroku, AWS EC2, Azure, Docker"),
        ("Authentication", "Clean login/registration with bcrypt + session management"),
        ("Diagnosis Page", "Drag-drop upload, real-time prediction, confidence bar"),
    ],
    has_right_panel=True,
    right_panel_items=[
        ("Premium UI", "Modern glassmorphism, gradients, responsive design"),
        ("PDF Reports", "Image, prediction, symptoms, recommendations"),
        ("Analysis History", "Track multiple predictions with thumbnails"),
        ("Chatbot", "AI assistant for user queries and guidance"),
    ]
)

# Slide 12: Conclusions and Future Scope
add_content_slide(
    prs,
    "Conclusions and Future Scope",
    [
        ("✅ Deep Learning Model", "Trained CNN/ResNet18 for 9-class classification"),
        ("✅ SOLID Architecture", "All 5 principles implemented with DI pattern"),
        ("✅ Production App", "Complete with auth, PDF, chatbot, testing"),
        ("✅ Skills Acquired", "PyTorch, Streamlit, software engineering patterns"),
    ],
    has_right_panel=True,
    right_panel_items=[
        ("🔮 More Diseases", "Expand to 20+ classes covering more crops"),
        ("🔮 Mobile App", "Android/iOS for field use"),
        ("🔮 Offline Mode", "Predictions without internet"),
        ("🔮 Multi-language", "Regional language support for farmers"),
    ]
)

# Slide 13: Thank You
add_thank_you_slide(prs)

# Save the presentation
output_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ppt_file = os.path.join(output_path, "crop_disease_detection_ppt.pptx")
prs.save(ppt_file)
print(f"\n✅ Presentation saved to: {ppt_file}")
print(f"📊 Total slides: {len(prs.slides)}")
print("\nSlide Contents:")
print("  0. Infosys Springboard Overview")
print("  1. Introduction to AI-Driven Disease Detection")
print("  2. Problem Statement & Challenges")
print("  3. Purpose of the Project")
print("  4. Dataset Description & Preprocessing")
print("  5. System Design and Flow")
print("  6. How Disease Detection Works")
print("  7. Model Architecture & Training")
print("  8. Tools and Technologies")
print("  9. Project Development Period")
print(" 10. Outcomes and Benefits")
print(" 11. Deployment & User Interface")
print(" 12. Conclusions and Future Scope")
print(" 13. Thank You")
