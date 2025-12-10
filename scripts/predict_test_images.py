"""
Script to predict crop disease classes for images in the test_images folder.

This script loads the trained model from models/crop_disease_model.pth and
predicts the disease class for each image in the data/test_images directory.
It displays the predictions with confidence scores and optionally saves
the results to a CSV file.
"""

import sys
import os
import json
import torch
from PIL import Image
import torchvision.transforms as transforms
from pathlib import Path
import csv
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.model import CropDiseaseClassifier


def load_config():
    """Load model configuration from config file."""
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'model_config.json')
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    class_names_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'class_names.json')
    with open(class_names_path, 'r') as f:
        class_names = json.load(f)['classes']
    
    return config, class_names


def load_model(model_path, num_classes, device):
    """Load the trained model from disk."""
    model = CropDiseaseClassifier(num_classes=num_classes)
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.to(device)
    model.eval()
    return model


def get_image_transform(config):
    """Create image transformation pipeline."""
    mean = config['preprocessing']['mean']
    std = config['preprocessing']['std']
    input_size = config['model']['input_size']
    
    transform = transforms.Compose([
        transforms.Resize((input_size[0], input_size[1])),
        transforms.ToTensor(),
        transforms.Normalize(mean=mean, std=std)
    ])
    
    return transform


def predict_image(model, image_path, transform, device, class_names):
    """
    Predict the class of a single image.
    
    Args:
        model: The trained model
        image_path: Path to the image file
        transform: Image transformation pipeline
        device: Device to run inference on
        class_names: List of class names
    
    Returns:
        dict: Dictionary containing prediction results
    """
    try:
        # Load and preprocess image
        image = Image.open(image_path).convert('RGB')
        input_tensor = transform(image).unsqueeze(0).to(device)
        
        # Make prediction
        with torch.no_grad():
            output = model(input_tensor)
            probabilities = output.squeeze().cpu().numpy()
            predicted_class_idx = probabilities.argmax()
            predicted_class = class_names[predicted_class_idx]
            confidence = probabilities[predicted_class_idx]
        
        return {
            'image_name': Path(image_path).name,
            'predicted_class': predicted_class,
            'confidence': float(confidence),
            'all_probabilities': {class_names[i]: float(probabilities[i]) for i in range(len(class_names))},
            'success': True,
            'error': None
        }
    
    except Exception as e:
        return {
            'image_name': Path(image_path).name,
            'predicted_class': None,
            'confidence': None,
            'all_probabilities': None,
            'success': False,
            'error': str(e)
        }


def predict_test_images(save_results=False):
    """
    Predict classes for all images in the test_images folder.
    
    Args:
        save_results (bool): Whether to save results to a CSV file
    """
    print("=" * 80)
    print("CROP DISEASE PREDICTION - TEST IMAGES")
    print("=" * 80)
    print()
    
    # Load configuration
    print("Loading configuration...")
    config, class_names = load_config()
    print(f"✓ Loaded {len(class_names)} classes: {', '.join(class_names)}")
    print()
    
    # Set device
    device = torch.device(config['inference']['device'])
    print(f"Using device: {device}")
    print()
    
    # Load model
    model_path = os.path.join(os.path.dirname(__file__), '..', config['model']['model_path'])
    if not os.path.exists(model_path):
        print(f"❌ Error: Model file not found at {model_path}")
        print("Please train the model first or run create_sample_model.py")
        return
    
    print(f"Loading model from: {model_path}")
    model = load_model(model_path, config['model']['num_classes'], device)
    print("✓ Model loaded successfully")
    print()
    
    # Get image transform
    transform = get_image_transform(config)
    
    # Get test images directory (at project root)
    test_images_dir = os.path.join(os.path.dirname(__file__), '..', 'test_images')
    if not os.path.exists(test_images_dir):
        print(f"❌ Error: Test images directory not found at {test_images_dir}")
        return
    
    # Find all image files
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif'}
    image_files = []
    for file in os.listdir(test_images_dir):
        if Path(file).suffix.lower() in image_extensions:
            image_files.append(os.path.join(test_images_dir, file))
    
    if not image_files:
        print(f"❌ No images found in {test_images_dir}")
        return
    
    print(f"Found {len(image_files)} images to process")
    print("=" * 80)
    print()
    
    # Process each image
    results = []
    confidence_threshold = config['inference']['confidence_threshold']
    
    for i, image_path in enumerate(image_files, 1):
        print(f"[{i}/{len(image_files)}] Processing: {Path(image_path).name}")
        
        result = predict_image(model, image_path, transform, device, class_names)
        results.append(result)
        
        if result['success']:
            confidence = result['confidence']
            predicted_class = result['predicted_class']
            
            # Determine if prediction meets confidence threshold
            meets_threshold = confidence >= confidence_threshold
            threshold_indicator = "✓" if meets_threshold else "⚠"
            
            print(f"  {threshold_indicator} Predicted: {predicted_class}")
            print(f"  Confidence: {confidence:.2%}")
            
            # Show all class probabilities
            print(f"  All probabilities:")
            for class_name, prob in result['all_probabilities'].items():
                bar_length = int(prob * 30)
                bar = "█" * bar_length + "░" * (30 - bar_length)
                marker = "←" if class_name == predicted_class else ""
                print(f"    {class_name:25s} {bar} {prob:.2%} {marker}")
            
            if not meets_threshold:
                print(f"  ⚠ Warning: Confidence below threshold ({confidence_threshold:.2%})")
        else:
            print(f"  ❌ Error: {result['error']}")
        
        print()
    
    # Summary statistics
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    
    successful_predictions = [r for r in results if r['success']]
    failed_predictions = [r for r in results if not r['success']]
    
    print(f"Total images processed: {len(results)}")
    print(f"Successful predictions: {len(successful_predictions)}")
    print(f"Failed predictions: {len(failed_predictions)}")
    print()
    
    if successful_predictions:
        # Class distribution
        class_counts = {}
        for result in successful_predictions:
            pred_class = result['predicted_class']
            class_counts[pred_class] = class_counts.get(pred_class, 0) + 1
        
        print("Predicted Class Distribution:")
        for class_name in class_names:
            count = class_counts.get(class_name, 0)
            percentage = (count / len(successful_predictions)) * 100 if successful_predictions else 0
            print(f"  {class_name:25s}: {count:3d} ({percentage:5.1f}%)")
        print()
        
        # Average confidence
        avg_confidence = sum(r['confidence'] for r in successful_predictions) / len(successful_predictions)
        print(f"Average Confidence: {avg_confidence:.2%}")
        
        # High confidence predictions
        high_confidence = [r for r in successful_predictions if r['confidence'] >= confidence_threshold]
        print(f"High Confidence Predictions (≥{confidence_threshold:.2%}): {len(high_confidence)}/{len(successful_predictions)}")
    
    # Save results to CSV if requested
    if save_results and results:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_dir = os.path.join(os.path.dirname(__file__), '..', 'results')
        os.makedirs(results_dir, exist_ok=True)
        
        csv_path = os.path.join(results_dir, f'predictions_{timestamp}.csv')
        
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=[
                'image_name', 'predicted_class', 'confidence', 
                'meets_threshold', 'success', 'error'
            ])
            writer.writeheader()
            
            for result in results:
                writer.writerow({
                    'image_name': result['image_name'],
                    'predicted_class': result.get('predicted_class', 'N/A'),
                    'confidence': f"{result['confidence']:.4f}" if result['confidence'] is not None else 'N/A',
                    'meets_threshold': result['confidence'] >= confidence_threshold if result['confidence'] is not None else 'N/A',
                    'success': result['success'],
                    'error': result['error'] if result['error'] else ''
                })
        
        print()
        print(f"✓ Results saved to: {csv_path}")
    
    print()
    print("=" * 80)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Predict crop disease classes for test images')
    parser.add_argument('--save-results', action='store_true', 
                       help='Save prediction results to a CSV file')
    
    args = parser.parse_args()
    
    predict_test_images(save_results=args.save_results)
