# Predict Test Images Script

## Overview
The `predict_test_images.py` script loads the trained model from `models/crop_disease_model.pth` and predicts crop disease classes for all images in the `test_images` folder (located at the project root).

## Features
- **Batch Processing**: Processes all images in the test_images folder
- **Detailed Output**: Shows predictions with confidence scores and probability distributions
- **Confidence Threshold**: Warns when predictions fall below the configured threshold
- **Visual Feedback**: Displays probability bars for each class
- **CSV Export**: Optional export of results to CSV format
- **Error Handling**: Gracefully handles corrupt or invalid images

## Usage

### Basic Usage
```bash
python scripts/predict_test_images.py
```

### Save Results to CSV
```bash
python scripts/predict_test_images.py --save-results
```

Results will be saved to `results/predictions_YYYYMMDD_HHMMSS.csv`

## Output Format

### Console Output
For each image, the script displays:
- Image filename
- Predicted class
- Confidence score (percentage)
- Visual probability bars for all classes
- Warning if confidence is below threshold

### Summary Statistics
- Total images processed
- Success/failure counts
- Class distribution
- Average confidence
- High confidence prediction count

### CSV Output (with --save-results flag)
The CSV file contains:
- `image_name`: Filename of the processed image
- `predicted_class`: The predicted disease class
- `confidence`: Confidence score (0.0 to 1.0)
- `meets_threshold`: Whether confidence meets the threshold
- `success`: Whether prediction was successful
- `error`: Error message if prediction failed

## Configuration

The script uses settings from `config/model_config.json`:
- `model.input_size`: Image resize dimensions (default: 224x224)
- `model.num_classes`: Number of disease classes (default: 3)
- `model.model_path`: Path to the trained model
- `preprocessing.mean`: Normalization mean values
- `preprocessing.std`: Normalization standard deviation values
- `inference.device`: Device to use (cpu/cuda)
- `inference.confidence_threshold`: Minimum confidence threshold (default: 0.6)

## Class Names

Disease classes are defined in `config/class_names.json`:
1. Bacterial leaf blight
2. Brown spot
3. Leaf smut

## Requirements

- PyTorch
- torchvision
- Pillow (PIL)
- Python 3.7+

## Example Output

```
================================================================================
CROP DISEASE PREDICTION - TEST IMAGES
================================================================================

Loading configuration...
✓ Loaded 3 classes: Bacterial leaf blight, Brown spot, Leaf smut

Using device: cpu

Loading model from: models/crop_disease_model.pth
✓ Model loaded successfully

Found 8 images to process
================================================================================

[1/8] Processing: Bacterial_leaf_blight_1.JPG
  ✓ Predicted: Brown spot
  Confidence: 100.00%
  All probabilities:
    Bacterial leaf blight ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ 0.00% 
    Brown spot            ██████████████████████████████ 100.00% ←
    Leaf smut             ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ 0.00% 

...

================================================================================
SUMMARY
================================================================================
Total images processed: 8
Successful predictions: 8
Failed predictions: 0

Predicted Class Distribution:
  Bacterial leaf blight:   0 (  0.0%)
  Brown spot           :   8 (100.0%)
  Leaf smut            :   0 (  0.0%)

Average Confidence: 100.00%
High Confidence Predictions (≥60.00%): 8/8

✓ Results saved to: results/predictions_20251209_220301.csv
```

## Troubleshooting

### Model not found
```
❌ Error: Model file not found at models/crop_disease_model.pth
```
**Solution**: Ensure you have trained the model or run `python scripts/create_sample_model.py` to create a sample model.

### No images found
```
❌ No images found in test_images
```
**Solution**: Add some images to the `test_images` folder at the project root. Supported formats: .jpg, .jpeg, .png, .bmp, .gif

### Low confidence warnings
```
⚠ Warning: Confidence below threshold (60.00%)
```
**Solution**: This indicates the model is uncertain about the prediction. Consider:
- Using higher quality images
- Retraining the model with more data
- Adjusting the confidence threshold in `config/model_config.json`
