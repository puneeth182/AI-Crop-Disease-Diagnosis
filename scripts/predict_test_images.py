"""
Script to predict crop disease classes for images.

This script provides an interactive menu to:
1. Upload images from local computer
2. Pick random images from the test dataset (data/finaldataset2026/test)

For option 2, the user can specify how many images to pick from each class.
It also compares predictions with actual class labels for accuracy calculation.
"""

import sys
import os
import json
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image
import torchvision.transforms as transforms
from torchvision import models
from pathlib import Path
import csv
import random
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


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
    """Load the trained ResNet18 model from disk."""
    # Create ResNet18 model with same architecture as training
    model = models.resnet18(weights=None)
    num_features = model.fc.in_features
    model.fc = nn.Linear(num_features, num_classes)
    
    # Load trained weights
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


def predict_image(model, image_path, transform, device, class_names, actual_class=None):
    """
    Predict the class of a single image.
    
    Args:
        model: The trained model
        image_path: Path to the image file
        transform: Image transformation pipeline
        device: Device to run inference on
        class_names: List of class names
        actual_class: The actual class label (from folder name) if known
    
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
            # Apply softmax to convert logits to probabilities (0-1 range)
            probabilities = F.softmax(output, dim=1).squeeze().cpu().numpy()
            predicted_class_idx = probabilities.argmax()
            predicted_class = class_names[predicted_class_idx]
            confidence = probabilities[predicted_class_idx]
        
        # Check if prediction is correct (if actual class is known)
        is_correct = None
        if actual_class is not None:
            is_correct = predicted_class == actual_class
        
        return {
            'image_path': str(image_path),
            'image_name': Path(image_path).name,
            'actual_class': actual_class,
            'predicted_class': predicted_class,
            'is_correct': is_correct,
            'confidence': float(confidence),
            'all_probabilities': {class_names[i]: float(probabilities[i]) for i in range(len(class_names))},
            'success': True,
            'error': None
        }
    
    except Exception as e:
        return {
            'image_path': str(image_path),
            'image_name': Path(image_path).name,
            'actual_class': actual_class,
            'predicted_class': None,
            'is_correct': None,
            'confidence': None,
            'all_probabilities': None,
            'success': False,
            'error': str(e)
        }


def get_images_from_local():
    """Get image paths from user input (local computer)."""
    print("\n" + "=" * 60)
    print("📁 LOCAL IMAGE UPLOAD")
    print("=" * 60)
    print("\nEnter the path(s) to your image(s).")
    print("You can enter:")
    print("  - A single image path")
    print("  - A folder path (all images in folder will be processed)")
    print("  - Multiple paths separated by commas")
    print("\nExample: C:\\Users\\myname\\Pictures\\leaf1.jpg")
    print("         or: C:\\Users\\myname\\test_folder")
    print()
    
    user_input = input("Enter path(s): ").strip()
    
    if not user_input:
        print("❌ No path provided.")
        return [], False
    
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'}
    image_files = []
    
    # Split by comma for multiple paths
    paths = [p.strip().strip('"').strip("'") for p in user_input.split(',')]
    
    for path in paths:
        path = Path(path)
        
        if not path.exists():
            print(f"⚠ Warning: Path not found: {path}")
            continue
        
        if path.is_file():
            if path.suffix.lower() in image_extensions:
                image_files.append((str(path), None))  # (path, actual_class)
            else:
                print(f"⚠ Warning: Not a supported image file: {path}")
        elif path.is_dir():
            # Get all images from directory
            found = 0
            for file in path.iterdir():
                if file.is_file() and file.suffix.lower() in image_extensions:
                    image_files.append((str(file), None))
                    found += 1
            print(f"  Found {found} images in: {path}")
    
    return image_files, False  # False = no actual class info


def get_images_from_test_dataset(config, base_dir):
    """Get random images from the test dataset based on user input."""
    print("\n" + "=" * 60)
    print("📂 TEST DATASET IMAGES")
    print("=" * 60)
    
    # Get test directory path
    test_dir = base_dir / config['training']['data_dir'] / 'test'
    
    if not test_dir.exists():
        print(f"❌ Error: Test directory not found at {test_dir}")
        return [], False
    
    # Get all class folders
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'}
    class_folders = [f for f in test_dir.iterdir() if f.is_dir()]
    
    if not class_folders:
        print(f"❌ Error: No class folders found in {test_dir}")
        return [], False
    
    # Display available classes and image counts
    print(f"\nTest directory: {test_dir}")
    print(f"\nAvailable classes ({len(class_folders)}):")
    print("-" * 40)
    
    class_info = {}
    for folder in sorted(class_folders):
        images = [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in image_extensions]
        class_info[folder.name] = images
        print(f"  {folder.name:30s} : {len(images):4d} images")
    
    print("-" * 40)
    
    # Ask user how many images per class
    print("\nHow many images do you want to pick from EACH class?")
    print("(Enter a number, or 'all' for all images)")
    
    while True:
        user_input = input("\nNumber of images per class: ").strip().lower()
        
        if user_input == 'all':
            images_per_class = float('inf')
            break
        
        try:
            images_per_class = int(user_input)
            if images_per_class < 1:
                print("Please enter a positive number.")
                continue
            break
        except ValueError:
            print("Please enter a valid number or 'all'.")
    
    # Collect random images from each class
    selected_images = []
    
    print(f"\nSelecting images...")
    for class_name, images in class_info.items():
        if not images:
            print(f"  {class_name}: No images available")
            continue
        
        # Select random images (up to requested count)
        count = min(images_per_class, len(images))
        if count == float('inf'):
            count = len(images)
        
        if images_per_class == float('inf'):
            selected = images
        else:
            selected = random.sample(images, int(count))
        
        # Store with actual class name
        for img in selected:
            selected_images.append((str(img), class_name))
        
        print(f"  {class_name}: Selected {len(selected)} images")
    
    print(f"\nTotal images selected: {len(selected_images)}")
    
    return selected_images, True  # True = has actual class info


def process_images(image_data, model, transform, device, class_names, config, has_actual_class=False, save_results=False):
    """Process a list of images and display predictions."""
    if not image_data:
        print("\n❌ No images to process.")
        return
    
    print("\n" + "=" * 70)
    print(f"PROCESSING {len(image_data)} IMAGES")
    print("=" * 70)
    
    results = []
    confidence_threshold = config['inference']['confidence_threshold']
    correct_count = 0
    total_with_labels = 0
    
    for i, (image_path, actual_class) in enumerate(image_data, 1):
        result = predict_image(model, image_path, transform, device, class_names, actual_class)
        results.append(result)
        
        if result['success']:
            confidence = result['confidence']
            predicted_class = result['predicted_class']
            
            # Build output line
            status_icon = "✓" if confidence >= confidence_threshold else "⚠"
            
            if has_actual_class and actual_class:
                total_with_labels += 1
                if result['is_correct']:
                    correct_count += 1
                    match_icon = "✅"
                else:
                    match_icon = "❌"
                
                print(f"[{i:3d}/{len(image_data)}] {Path(image_path).name[:40]:40s}")
                print(f"         Actual: {actual_class}")
                print(f"         Predicted: {predicted_class} ({confidence:.1%}) {match_icon}")
            else:
                print(f"[{i:3d}/{len(image_data)}] {Path(image_path).name[:40]:40s}")
                print(f"         Predicted: {predicted_class} ({confidence:.1%}) {status_icon}")
            
            print()
        else:
            print(f"[{i:3d}/{len(image_data)}] {Path(image_path).name[:40]:40s}")
            print(f"         ❌ Error: {result['error']}")
            print()
    
    # Summary statistics
    print_summary(results, class_names, confidence_threshold, has_actual_class, correct_count, total_with_labels, save_results)


def print_summary(results, class_names, confidence_threshold, has_actual_class, correct_count, total_with_labels, save_results=False):
    """Print summary statistics for predictions."""
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    
    successful_predictions = [r for r in results if r['success']]
    failed_predictions = [r for r in results if not r['success']]
    
    print(f"Total images processed: {len(results)}")
    print(f"Successful predictions: {len(successful_predictions)}")
    print(f"Failed predictions: {len(failed_predictions)}")
    
    # Show accuracy if we have actual class labels
    if has_actual_class and total_with_labels > 0:
        accuracy = (correct_count / total_with_labels) * 100
        print()
        print(f"{'='*40}")
        print(f"🎯 ACCURACY: {correct_count}/{total_with_labels} = {accuracy:.1f}%")
        print(f"{'='*40}")
    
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
        print(f"Average Confidence: {avg_confidence:.1%}")
        
        # High confidence predictions
        high_confidence = [r for r in successful_predictions if r['confidence'] >= confidence_threshold]
        print(f"High Confidence (≥{confidence_threshold:.0%}): {len(high_confidence)}/{len(successful_predictions)}")
        
        # Accuracy details per class if we have actual labels
        if has_actual_class:
            print()
            print("Per-Class Accuracy:")
            class_correct = {}
            class_total = {}
            for result in successful_predictions:
                if result['actual_class']:
                    actual = result['actual_class']
                    class_total[actual] = class_total.get(actual, 0) + 1
                    if result['is_correct']:
                        class_correct[actual] = class_correct.get(actual, 0) + 1
            
            for class_name in sorted(class_total.keys()):
                total = class_total[class_name]
                correct = class_correct.get(class_name, 0)
                acc = (correct / total) * 100 if total > 0 else 0
                status = "✅" if acc >= 50 else "❌"
                print(f"  {class_name:25s}: {correct:2d}/{total:2d} = {acc:5.1f}% {status}")
    
    # Save results to CSV if requested
    if save_results and results:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_dir = os.path.join(os.path.dirname(__file__), '..', 'results')
        os.makedirs(results_dir, exist_ok=True)
        
        csv_path = os.path.join(results_dir, f'predictions_{timestamp}.csv')
        
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=[
                'image_name', 'actual_class', 'predicted_class', 'is_correct',
                'confidence', 'success', 'error'
            ])
            writer.writeheader()
            
            for result in results:
                writer.writerow({
                    'image_name': result['image_name'],
                    'actual_class': result.get('actual_class', 'N/A') or 'N/A',
                    'predicted_class': result.get('predicted_class', 'N/A') or 'N/A',
                    'is_correct': result.get('is_correct', 'N/A') if result.get('is_correct') is not None else 'N/A',
                    'confidence': f"{result['confidence']:.4f}" if result['confidence'] is not None else 'N/A',
                    'success': result['success'],
                    'error': result['error'] if result['error'] else ''
                })
        
        print()
        print(f"✓ Results saved to: {csv_path}")
    
    print()
    print("=" * 70)


def show_menu():
    """Display the main menu and get user choice."""
    print("\n" + "=" * 60)
    print("🌾 CROP DISEASE PREDICTION")
    print("=" * 60)
    print("\nSelect image source:")
    print()
    print("  1. Upload from local computer")
    print("  2. Pick from test dataset (with accuracy check)")
    print("  3. Exit")
    print()
    
    while True:
        choice = input("Enter your choice (1/2/3): ").strip()
        if choice in ['1', '2', '3']:
            return int(choice)
        print("Invalid choice. Please enter 1, 2, or 3.")


def main():
    """Main function with interactive menu."""
    print("=" * 60)
    print("CROP DISEASE CLASSIFIER - Interactive Prediction")
    print("=" * 60)
    
    # Load configuration
    print("\nLoading configuration...")
    config, class_names = load_config()
    base_dir = Path(__file__).parent.parent
    print(f"✓ Loaded {len(class_names)} classes")
    
    # Set device
    device = torch.device(config['inference']['device'])
    print(f"Using device: {device}")
    
    # Load model
    model_path = base_dir / config['model']['model_path']
    if not model_path.exists():
        print(f"\n❌ Error: Model file not found at {model_path}")
        print("Please train the model first using train_model.py")
        return
    
    print(f"Loading model from: {model_path}")
    model = load_model(str(model_path), config['model']['num_classes'], device)
    print("✓ Model loaded successfully")
    
    # Get image transform
    transform = get_image_transform(config)
    
    # Main menu loop
    while True:
        choice = show_menu()
        
        if choice == 1:
            # Local computer upload
            image_data, has_actual_class = get_images_from_local()
            if image_data:
                save_choice = input("\nSave results to CSV? (y/n): ").strip().lower() == 'y'
                process_images(image_data, model, transform, device, class_names, config, 
                             has_actual_class=has_actual_class, save_results=save_choice)
        
        elif choice == 2:
            # Test dataset
            image_data, has_actual_class = get_images_from_test_dataset(config, base_dir)
            if image_data:
                save_choice = input("\nSave results to CSV? (y/n): ").strip().lower() == 'y'
                process_images(image_data, model, transform, device, class_names, config,
                             has_actual_class=has_actual_class, save_results=save_choice)
        
        elif choice == 3:
            print("\n👋 Goodbye!")
            break
        
        # Ask if user wants to continue
        if choice in [1, 2]:
            continue_choice = input("\nDo you want to process more images? (y/n): ").strip().lower()
            if continue_choice != 'y':
                print("\n👋 Goodbye!")
                break


if __name__ == "__main__":
    main()
