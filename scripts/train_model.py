"""
Training script for the Crop Disease Classifier using ResNet18.

This script trains a ResNet18 model with transfer learning on the crop disease dataset.
All hyperparameters are controlled from config/model_config.json.

Features:
- ResNet18 with pretrained weights (transfer learning)
- Frozen feature extractor, trainable classifier
- Data augmentation for training
- Classification report and confusion matrix
- Training curves visualization
"""

import sys
import os
import json
import time
from pathlib import Path
from datetime import datetime

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import datasets, transforms, models
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report
import numpy as np

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


def load_config():
    """Load configuration from model_config.json."""
    base_dir = Path(__file__).parent.parent
    config_path = base_dir / 'config' / 'model_config.json'
    
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    return config, base_dir


def get_data_transforms(image_size, mean, std):
    """Create data transforms for training and validation/testing."""
    
    train_transforms = transforms.Compose([
        transforms.Resize((image_size, image_size)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(brightness=0.2, contrast=0.2),
        transforms.ToTensor(),
        transforms.Normalize(mean=mean, std=std)
    ])
    
    valid_test_transforms = transforms.Compose([
        transforms.Resize((image_size, image_size)),
        transforms.ToTensor(),
        transforms.Normalize(mean=mean, std=std)
    ])
    
    return train_transforms, valid_test_transforms


def create_model(num_classes, device):
    """Create ResNet18 model with transfer learning."""
    
    print("Loading ResNet18 with pretrained weights...")
    model = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
    
    # Freeze all feature extractor layers
    for param in model.parameters():
        param.requires_grad = False
    
    # Replace the final fully connected layer
    num_features = model.fc.in_features
    model.fc = nn.Linear(num_features, num_classes)
    
    model = model.to(device)
    
    # Count trainable parameters
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total_params = sum(p.numel() for p in model.parameters())
    print(f"Trainable parameters: {trainable_params:,} / {total_params:,}")
    
    return model


def train_epoch(model, dataloader, criterion, optimizer, device, dataset_size):
    """Train for one epoch."""
    model.train()
    running_loss = 0.0
    running_corrects = 0
    
    for images, labels in dataloader:
        images = images.to(device)
        labels = labels.to(device)
        
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()
        
        _, preds = torch.max(outputs, 1)
        running_loss += loss.item() * images.size(0)
        running_corrects += torch.sum(preds == labels.data)
    
    epoch_loss = running_loss / dataset_size
    epoch_acc = running_corrects.double() / dataset_size
    
    return epoch_loss, epoch_acc.item()


def validate(model, dataloader, criterion, device, dataset_size):
    """Validate the model."""
    model.eval()
    running_loss = 0.0
    running_corrects = 0
    
    with torch.no_grad():
        for images, labels in dataloader:
            images = images.to(device)
            labels = labels.to(device)
            
            outputs = model(images)
            loss = criterion(outputs, labels)
            
            _, preds = torch.max(outputs, 1)
            running_loss += loss.item() * images.size(0)
            running_corrects += torch.sum(preds == labels.data)
    
    epoch_loss = running_loss / dataset_size
    epoch_acc = running_corrects.double() / dataset_size
    
    return epoch_loss, epoch_acc.item()


def test_model(model, dataloader, class_names, device):
    """Test the model and print classification report."""
    model.eval()
    y_true, y_pred = [], []
    
    with torch.no_grad():
        for images, labels in dataloader:
            images = images.to(device)
            outputs = model(images)
            _, preds = torch.max(outputs, 1)
            
            y_true.extend(labels.numpy())
            y_pred.extend(preds.cpu().numpy())
    
    print("\n📊 Test Classification Report:")
    print(classification_report(y_true, y_pred, target_names=class_names, zero_division=0))
    
    return y_true, y_pred


def plot_training_history(train_losses, valid_losses, train_accs, valid_accs, save_path):
    """Plot and save training history."""
    plt.figure(figsize=(12, 5))
    
    plt.subplot(1, 2, 1)
    plt.plot(train_losses, label="Train Loss")
    plt.plot(valid_losses, label="Val Loss")
    plt.legend()
    plt.title("Loss Curve")
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.grid(True)
    
    plt.subplot(1, 2, 2)
    plt.plot(train_accs, label="Train Acc")
    plt.plot(valid_accs, label="Val Acc")
    plt.legend()
    plt.title("Accuracy Curve")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")
    plt.grid(True)
    
    plt.tight_layout()
    plt.savefig(save_path)
    print(f"Training history plot saved to: {save_path}")


def train_model():
    """Main training function."""
    
    # Load configuration
    config, base_dir = load_config()
    
    print("=" * 60)
    print("Crop Disease Classifier - ResNet18 Training")
    print("=" * 60)
    
    # Extract configuration values
    IMAGE_SIZE = config['model']['input_size'][0]
    BATCH_SIZE = config['training']['batch_size']
    EPOCHS = config['training']['epochs']
    LEARNING_RATE = config['training']['learning_rate']
    DATA_DIR = base_dir / config['training']['data_dir']
    
    mean = config['preprocessing']['mean']
    std = config['preprocessing']['std']
    
    print(f"\nConfiguration:")
    print(f"  Image Size: {IMAGE_SIZE}x{IMAGE_SIZE}")
    print(f"  Batch Size: {BATCH_SIZE}")
    print(f"  Epochs: {EPOCHS}")
    print(f"  Learning Rate: {LEARNING_RATE}")
    print(f"  Data Directory: {DATA_DIR}")
    
    # Device configuration
    DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"\nUsing device: {DEVICE}")
    
    # Model save path
    MODEL_SAVE_DIR = base_dir / 'models'
    MODEL_SAVE_DIR.mkdir(exist_ok=True)
    MODEL_SAVE_PATH = MODEL_SAVE_DIR / 'best_crop_disease_model.pth'
    print(f"Model will be saved to: {MODEL_SAVE_PATH}")
    
    # Create data transforms
    train_transforms, valid_test_transforms = get_data_transforms(IMAGE_SIZE, mean, std)
    
    # Load datasets using ImageFolder
    print("\nLoading datasets...")
    train_dataset = datasets.ImageFolder(
        DATA_DIR / "train",
        transform=train_transforms
    )
    
    valid_dataset = datasets.ImageFolder(
        DATA_DIR / "valid",
        transform=valid_test_transforms
    )
    
    test_dataset = datasets.ImageFolder(
        DATA_DIR / "test",
        transform=valid_test_transforms
    )
    
    class_names = train_dataset.classes
    num_classes = len(class_names)
    
    print(f"Classes ({num_classes}): {class_names}")
    print(f"Training samples: {len(train_dataset)}")
    print(f"Validation samples: {len(valid_dataset)}")
    print(f"Test samples: {len(test_dataset)}")
    
    # Create data loaders
    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True, num_workers=0)
    valid_loader = DataLoader(valid_dataset, batch_size=BATCH_SIZE, shuffle=False, num_workers=0)
    test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE, shuffle=False, num_workers=0)
    
    # Create model
    print("\n" + "-" * 60)
    model = create_model(num_classes, DEVICE)
    
    # Loss and optimizer (only train the classifier layer)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.fc.parameters(), lr=LEARNING_RATE)
    
    # Training history
    train_losses, valid_losses = [], []
    train_accs, valid_accs = [], []
    
    best_val_acc = 0.0
    
    print("\n" + "=" * 60)
    print("Starting Training...")
    print("=" * 60)
    
    start_time = time.time()
    
    for epoch in range(EPOCHS):
        print(f"\nEpoch {epoch+1}/{EPOCHS}")
        print("-" * 30)
        
        epoch_start = time.time()
        
        # Train
        train_loss, train_acc = train_epoch(
            model, train_loader, criterion, optimizer, DEVICE, len(train_dataset)
        )
        
        # Validate
        val_loss, val_acc = validate(
            model, valid_loader, criterion, DEVICE, len(valid_dataset)
        )
        
        epoch_time = time.time() - epoch_start
        
        # Save history
        train_losses.append(train_loss)
        train_accs.append(train_acc)
        valid_losses.append(val_loss)
        valid_accs.append(val_acc)
        
        print(f"Train Loss: {train_loss:.4f} | Train Acc: {train_acc:.4f}")
        print(f"Val   Loss: {val_loss:.4f} | Val   Acc: {val_acc:.4f}")
        print(f"Time: {epoch_time:.1f}s")
        
        # Save best model
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            torch.save(model.state_dict(), MODEL_SAVE_PATH)
            print("✅ Best model saved!")
    
    total_time = time.time() - start_time
    
    print("\n" + "=" * 60)
    print("Training Completed!")
    print("=" * 60)
    print(f"Total training time: {total_time/60:.1f} minutes")
    print(f"Best validation accuracy: {best_val_acc:.4f}")
    
    # Load best model for testing
    print("\nLoading best model for testing...")
    model.load_state_dict(torch.load(MODEL_SAVE_PATH, map_location=DEVICE))
    
    # Test the model
    test_model(model, test_loader, class_names, DEVICE)
    
    # Also save to the configured model path
    final_model_path = base_dir / config['model']['model_path']
    torch.save(model.state_dict(), final_model_path)
    print(f"\nFinal model saved to: {final_model_path}")
    print(f"Best model saved to: {MODEL_SAVE_PATH}")
    
    # Update class names in config
    class_names_path = base_dir / 'config' / 'class_names.json'
    class_names_data = {'classes': class_names}
    with open(class_names_path, 'w') as f:
        json.dump(class_names_data, f, indent=2)
    print(f"Class names updated in: {class_names_path}")
    
    # Plot training history
    plot_path = MODEL_SAVE_DIR / 'training_history.png'
    plot_training_history(train_losses, valid_losses, train_accs, valid_accs, plot_path)
    
    # Save training history as JSON
    history = {
        'train_loss': train_losses,
        'train_acc': train_accs,
        'val_loss': valid_losses,
        'val_acc': valid_accs
    }
    history_path = MODEL_SAVE_DIR / 'training_history.json'
    with open(history_path, 'w') as f:
        json.dump(history, f, indent=2)
    print(f"Training history saved to: {history_path}")
    
    print("\n✓ Training complete! You can now use the trained model for inference.")


if __name__ == "__main__":
    train_model()
