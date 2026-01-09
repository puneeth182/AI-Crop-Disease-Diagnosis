"""Full test of PDF generation"""
import sys
sys.path.insert(0, '.')

from PIL import Image
import numpy as np
from src.pdf_report_generator import PDFReportGenerator

print("Step 1: Creating test image...")
test_image = Image.fromarray(np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8))
print(f"  Image size: {test_image.size}")
print(f"  Image mode: {test_image.mode}")

print("\nStep 2: Creating PDF generator...")
generator = PDFReportGenerator()
print("  Generator created successfully")

print("\nStep 3: Generating PDF...")
try:
    pdf_bytes = generator.generate_report(
        filename="test_leaf.jpg",
        disease="Brown spot",
        confidence=56.64,
        image=test_image
    )
    print(f"  PDF generated successfully!")
    print(f"  PDF size: {len(pdf_bytes)} bytes")
    print(f"  First 10 bytes: {pdf_bytes[:10]}")
    
    # Check if it's a valid PDF (starts with %PDF)
    if pdf_bytes[:4] == b'%PDF':
        print("  ✓ Valid PDF header detected")
    else:
        print(f"  ✗ Invalid PDF header: {pdf_bytes[:4]}")
    
    # Save to file
    output_path = "test_output.pdf"
    with open(output_path, "wb") as f:
        f.write(pdf_bytes)
    print(f"\nStep 4: Saved PDF to {output_path}")
    
    # Verify file exists
    import os
    if os.path.exists(output_path):
        file_size = os.path.getsize(output_path)
        print(f"  File exists: {output_path}")
        print(f"  File size on disk: {file_size} bytes")
    
except Exception as e:
    print(f"  ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n=== TEST COMPLETE ===")
