"""
PDF Report Generator Module

This module provides functionality to generate professional PDF reports
for crop disease diagnosis results using ReportLab.
"""

import io
import os
import tempfile
from datetime import datetime
from typing import Optional, Tuple
from PIL import Image

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, 
    Paragraph, 
    Spacer, 
    Table, 
    TableStyle,
    Image as RLImage,
    HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT


class PDFReportGenerator:
    """
    Generates PDF reports for crop disease diagnosis results.
    """
    
    AUTHOR = "puneeth-nakka"
    
    def __init__(self):
        """Initialize PDF report generator with default styles."""
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self) -> None:
        """Setup custom paragraph styles for the report."""
        # Title style
        if 'ReportTitle' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='ReportTitle',
                parent=self.styles['Heading1'],
                fontSize=26,
                spaceAfter=20,
                alignment=TA_CENTER,
                textColor=colors.HexColor('#1a365d'),
                fontName='Helvetica-Bold'
            ))
        
        # Section header style
        if 'SectionHeader' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='SectionHeader',
                parent=self.styles['Heading2'],
                fontSize=14,
                spaceBefore=15,
                spaceAfter=10,
                textColor=colors.HexColor('#1a365d'),
                fontName='Helvetica-Bold'
            ))
        
        # Normal text
        if 'InfoText' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='InfoText',
                parent=self.styles['Normal'],
                fontSize=11,
                spaceAfter=5
            ))
        
        # Recommendation style
        if 'Recommendation' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='Recommendation',
                parent=self.styles['Normal'],
                fontSize=11,
                leftIndent=20,
                spaceBefore=5
            ))
        
        # Footer style
        if 'Footer' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='Footer',
                parent=self.styles['Normal'],
                fontSize=9,
                alignment=TA_CENTER,
                textColor=colors.gray,
                fontName='Helvetica-Oblique'
            ))
        
        # Disease detail style
        if 'DiseaseDetail' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='DiseaseDetail',
                parent=self.styles['Normal'],
                fontSize=10,
                spaceBefore=3,
                spaceAfter=3,
                leftIndent=10
            ))
        
        # Disease section header style
        if 'DiseaseSection' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='DiseaseSection',
                parent=self.styles['Normal'],
                fontSize=11,
                spaceBefore=10,
                spaceAfter=5,
                textColor=colors.HexColor('#2d5016'),
                fontName='Helvetica-Bold'
            ))
    
    def _add_disease_details(self, elements: list, disease_info: dict) -> None:
        """
        Add disease details section to PDF elements.
        
        Args:
            elements: List of PDF elements to append to
            disease_info: Dictionary containing disease information
        """
        elements.append(Paragraph("Disease Information", self.styles['SectionHeader']))
        
        # Check if healthy - show condensed message
        is_healthy = 'healthy' in disease_info.get('disease', '').lower()
        
        if is_healthy:
            elements.append(Paragraph(
                "Your crop appears to be healthy! Maintain good agricultural practices.",
                self.styles['DiseaseDetail']
            ))
            elements.append(Spacer(1, 10))
            return
        
        # Causal Organism
        causal_organism = disease_info.get('causal_organism', 'N/A')
        if causal_organism and causal_organism != 'N/A':
            elements.append(Paragraph("Causal Organism:", self.styles['DiseaseSection']))
            elements.append(Paragraph(str(causal_organism), self.styles['DiseaseDetail']))
        
        # Symptoms
        symptoms = disease_info.get('symptoms', 'N/A')
        if symptoms and symptoms != 'N/A':
            elements.append(Paragraph("Symptoms:", self.styles['DiseaseSection']))
            elements.append(Paragraph(str(symptoms), self.styles['DiseaseDetail']))
        
        # Favourable Conditions
        conditions = disease_info.get('favourable_conditions', 'N/A')
        if conditions and conditions != 'N/A':
            elements.append(Paragraph("Favourable Conditions:", self.styles['DiseaseSection']))
            elements.append(Paragraph(str(conditions), self.styles['DiseaseDetail']))
        
        # Occurrence
        occurrence = disease_info.get('occurrence', 'N/A')
        if occurrence and occurrence != 'N/A':
            elements.append(Paragraph("Occurrence & Distribution:", self.styles['DiseaseSection']))
            elements.append(Paragraph(str(occurrence), self.styles['DiseaseDetail']))
        
        elements.append(Spacer(1, 15))
        
        # Management Section
        elements.append(Paragraph("Management Strategies", self.styles['SectionHeader']))
        
        # Cultural Practices
        cultural = disease_info.get('management_cultural', 'N/A')
        if cultural and cultural != 'N/A':
            elements.append(Paragraph("Cultural Practices:", self.styles['DiseaseSection']))
            elements.append(Paragraph(str(cultural), self.styles['DiseaseDetail']))
        
        # Host Plant Resistance
        resistance = disease_info.get('management_resistance', 'N/A')
        if resistance and resistance != 'N/A':
            elements.append(Paragraph("Host Plant Resistance:", self.styles['DiseaseSection']))
            elements.append(Paragraph(str(resistance), self.styles['DiseaseDetail']))
        
        # Biological Control
        biological = disease_info.get('management_biological', 'N/A')
        if biological and biological != 'N/A':
            elements.append(Paragraph("Biological Control:", self.styles['DiseaseSection']))
            elements.append(Paragraph(str(biological), self.styles['DiseaseDetail']))
        
        # Chemical & Fertilizers
        chemical = disease_info.get('management_chemical', 'N/A')
        if chemical and chemical != 'N/A':
            elements.append(Paragraph("Chemical & Fertilizers:", self.styles['DiseaseSection']))
            elements.append(Paragraph(str(chemical), self.styles['DiseaseDetail']))
        
        elements.append(Spacer(1, 20))
    
    def generate_report(
        self,
        filename: str,
        disease: str,
        confidence: float,
        image: Optional[Image.Image] = None,
        disease_info: Optional[dict] = None
    ) -> Tuple[bytes, str]:
        """
        Generate a PDF report for a crop disease diagnosis.
        
        Args:
            filename: Name of the uploaded image file
            disease: Detected disease name
            confidence: Confidence score percentage
            image: Optional PIL image
            disease_info: Optional disease details from Excel
        
        Returns:
            Tuple[bytes, str]: PDF bytes and filename
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=50,
            leftMargin=50,
            topMargin=40,
            bottomMargin=40,
            title=f"Crop Disease Report - {filename}"
        )
        
        elements = []
        
        # Title
        elements.append(Paragraph(
            "Crop Disease Detection Report",
            self.styles['ReportTitle']
        ))
        
        # Horizontal line
        elements.append(HRFlowable(
            width="100%",
            thickness=2,
            color=colors.HexColor('#1a365d'),
            spaceAfter=20
        ))
        
        # Info table (Report Generated, Filename, Disease, Confidence)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        info_data = [
            ['Report Generated:', timestamp],
            ['Filename:', filename],
            ['Detected Disease:', disease],
            ['Confidence Score:', f'{confidence:.2f}%']
        ]
        
        info_table = Table(info_data, colWidths=[2.2*inch, 4.2*inch])
        info_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f8fafc')),
        ]))
        elements.append(info_table)
        
        elements.append(Spacer(1, 20))
        
        # Detection Summary Section
        elements.append(Paragraph("Detection Summary", self.styles['SectionHeader']))
        
        summary_data = [
            ['Class', 'Confidence'],
            [disease, f'{confidence:.2f}%']
        ]
        
        summary_table = Table(summary_data, colWidths=[3.2*inch, 3.2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3182ce')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#3182ce')),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('FONTSIZE', (0, 1), (-1, -1), 11),
        ]))
        elements.append(summary_table)
        
        elements.append(Spacer(1, 25))
        
        # Visual Results - Image
        if image is not None:
            elements.append(Paragraph("Visual Results", self.styles['SectionHeader']))
            elements.append(Paragraph("Original Image:", self.styles['InfoText']))
            elements.append(Spacer(1, 10))
            
            # Use original image for high-quality PDF (don't use resized versions)
            img_buffer = io.BytesIO()
            if image.mode in ('RGBA', 'P'):
                image = image.convert('RGB')
            # Save at high quality to ensure file size is realistic
            image.save(img_buffer, format='JPEG', quality=95)
            img_buffer.seek(0)
            
            # Scale image for page fit
            img_width, img_height = image.size
            max_width = 4.8 * inch
            max_height = 4.0 * inch
            scale = min(max_width / img_width, max_height / img_height)
            display_width = img_width * scale
            display_height = img_height * scale
            
            rl_image = RLImage(img_buffer, width=display_width, height=display_height)
            rl_image.hAlign = 'LEFT'
            elements.append(rl_image)
        
        elements.append(Spacer(1, 20))
        
        # Disease Details Section (from Excel)
        if disease_info:
            self._add_disease_details(elements, disease_info)
        
        # Recommendations
        elements.append(Paragraph("Recommendations", self.styles['SectionHeader']))
        
        recommendations = [
            "1. Consult with local agricultural extension officer",
            "2. Monitor crops regularly for symptom progression",
            "3. Consider soil and tissue testing",
            "4. Maintain proper crop hygiene practices"
        ]
        
        for rec in recommendations:
            elements.append(Paragraph(rec, self.styles['Recommendation']))
        
        elements.append(Spacer(1, 40))
        
        # Footer
        elements.append(HRFlowable(width="100%", thickness=1, color=colors.gray))
        elements.append(Spacer(1, 10))
        elements.append(Paragraph(
            "This report is generated automatically based on computer vision analysis.",
            self.styles['Footer']
        ))
        elements.append(Paragraph(
            f"Analyzed by: {self.AUTHOR} | {timestamp}",
            self.styles['Footer']
        ))
        
        # Build PDF
        try:
            doc.build(elements)
        except Exception as e:
            # Fallback if image building fails
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4)
            doc.build([Paragraph(f"Error generating full report: {str(e)}", self.styles['Normal'])])
            
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        # Filename with timestamp
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_filename = f"crop_disease_report_{ts}.pdf"
        
        return pdf_bytes, pdf_filename

    def generate_full_history_report(
        self,
        history: list,
        disease_info_list: list = None
    ) -> Tuple[bytes, str]:
        """
        Generate a PDF report for the complete prediction history.
        
        Args:
            history: List of prediction dictionaries with keys:
                     'image', 'filename', 'disease', 'confidence'
            disease_info_list: Optional list of disease info dicts (same order as history)
        
        Returns:
            Tuple[bytes, str]: PDF bytes and filename
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=50,
            leftMargin=50,
            topMargin=40,
            bottomMargin=40,
            title="Full Prediction History Report"
        )
        
        elements = []
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Title
        elements.append(Paragraph(
            "Full Prediction History Report",
            self.styles['ReportTitle']
        ))
        
        # Horizontal line
        elements.append(HRFlowable(
            width="100%",
            thickness=2,
            color=colors.HexColor('#1a365d'),
            spaceAfter=20
        ))
        
        # Summary info
        info_data = [
            ['Report Generated:', timestamp],
            ['Total Predictions:', str(len(history))],
            ['Generated By:', self.AUTHOR]
        ]
        
        info_table = Table(info_data, colWidths=[2.2*inch, 4.2*inch])
        info_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f8fafc')),
        ]))
        elements.append(info_table)
        elements.append(Spacer(1, 20))
        
        # Summary Table of All Predictions
        elements.append(Paragraph("Predictions Summary", self.styles['SectionHeader']))
        
        summary_data = [['#', 'Filename', 'Disease', 'Confidence']]
        for idx, item in enumerate(history, 1):
            summary_data.append([
                str(idx),
                item['filename'][:25] + '...' if len(item['filename']) > 25 else item['filename'],
                item['disease'],
                f"{item['confidence']:.2f}%"
            ])
        
        summary_table = Table(summary_data, colWidths=[0.4*inch, 2.2*inch, 2.2*inch, 1.4*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3182ce')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#3182ce')),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f4f8')]),
        ]))
        elements.append(summary_table)
        elements.append(Spacer(1, 30))
        
        # Detailed sections for each prediction
        elements.append(Paragraph("Detailed Analysis", self.styles['SectionHeader']))
        elements.append(Spacer(1, 10))
        
        for idx, item in enumerate(history, 1):
            # Prediction header
            elements.append(Paragraph(
                f"Analysis #{idx}: {item['filename']}",
                self.styles['SectionHeader']
            ))
            
            # Details table
            detail_data = [
                ['Disease Detected:', item['disease']],
                ['Confidence Score:', f"{item['confidence']:.2f}%"]
            ]
            
            detail_table = Table(detail_data, colWidths=[2*inch, 4*inch])
            detail_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            elements.append(detail_table)
            
            # Add image if available
            if item.get('image') is not None:
                elements.append(Spacer(1, 10))
                
                img = item['image']
                img_buffer = io.BytesIO()
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')
                img.save(img_buffer, format='JPEG', quality=85)
                img_buffer.seek(0)
                
                # Scale image for smaller display in history report
                img_width, img_height = img.size
                max_width = 3.5 * inch
                max_height = 2.8 * inch
                scale = min(max_width / img_width, max_height / img_height)
                display_width = img_width * scale
                display_height = img_height * scale
                
                rl_image = RLImage(img_buffer, width=display_width, height=display_height)
                rl_image.hAlign = 'LEFT'
                elements.append(rl_image)
            
            # Add disease details if available
            if disease_info_list and idx <= len(disease_info_list) and disease_info_list[idx-1]:
                self._add_disease_details(elements, disease_info_list[idx-1])
            
            elements.append(Spacer(1, 15))
            elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#e2e8f0')))
            elements.append(Spacer(1, 15))
        
        # Footer
        elements.append(Spacer(1, 20))
        elements.append(HRFlowable(width="100%", thickness=1, color=colors.gray))
        elements.append(Spacer(1, 10))
        elements.append(Paragraph(
            "This report is generated automatically based on computer vision analysis.",
            self.styles['Footer']
        ))
        elements.append(Paragraph(
            f"Analyzed by: {self.AUTHOR} | {timestamp}",
            self.styles['Footer']
        ))
        
        # Build PDF
        try:
            doc.build(elements)
        except Exception as e:
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4)
            doc.build([Paragraph(f"Error generating full report: {str(e)}", self.styles['Normal'])])
        
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        # Filename with timestamp
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_filename = f"crop_disease_full_history_{ts}.pdf"
        
        return pdf_bytes, pdf_filename
