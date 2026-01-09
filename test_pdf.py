"""Test PDF generation to identify issues"""
from PIL import Image
import numpy as np
from src.pdf_report_generator import PDFReportGenerator

# Create a test image
test_image = Image.fromarray(np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8))

# Generate PDF
generator = PDFReportGenerator()
try:
    pdf_bytes = generator.generate_report(
        filename="test_image.jpg",
        disease="Brown spot",
        confidence=56.64,
        image=test_image
    )
    
    # Save to file
    with open("test_report.pdf", "wb") as f:
        f.write(pdf_bytes)
    
    print("PDF generated successfully!")
    print(f"PDF size: {len(pdf_bytes)} bytes")
except Exception as e:
    print(f"Error generating PDF: {e}")
    import traceback
    traceback.print_exc()
