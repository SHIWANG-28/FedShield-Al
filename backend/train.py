from heart_model import train_and_save


if __name__ == "__main__":
    metrics = train_and_save(force_download=False)

    print("\n========== REAL MODEL REPORT ==========")
    print(f"Dataset        : {metrics['dataset_name']}")
    print(f"Dataset Size   : {metrics['dataset_size']}")
    print(f"Accuracy       : {metrics['accuracy']}%")
    print(f"Precision      : {metrics['precision']}%")
    print(f"Recall         : {metrics['recall']}%")
    print(f"F1 Score       : {metrics['f1']}%")
    print(f"ROC AUC        : {metrics['roc_auc']}%")
    print(f"Train Accuracy : {metrics['train_accuracy']}%")
    print(f"Test Accuracy  : {metrics['test_accuracy']}%")
    print(f"Overfit Gap    : {metrics['overfitting_gap']}%")
    print("\nSaved model and metrics in backend/models")
