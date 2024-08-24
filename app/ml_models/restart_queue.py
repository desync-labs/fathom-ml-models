import argparse
from app.utils.model_training_queue import reset_training_status_to_pending

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Reset training status to pending.')
    parser.add_argument('asset', type=str, help='Asset name (XDC or CGO).')
    
    args = parser.parse_args()
    
    reset_training_status_to_pending(args.asset)
    print(f"Replaced status for running {args.asset} models fromm TRAINING to PENDING")