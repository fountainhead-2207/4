# main.py
import sys
import argparse
from modules.camera_sender import run_camera_server
from modules.spark_processor import run_spark_processor

def main():
    parser = argparse.ArgumentParser(description="Chương trình Xử lý Big Data & AI")
    parser.add_argument('mode', choices=['server', 'client'], 
                        help="Chọn 'server' để chạy Camera, 'client' để chạy Spark xử lý")

    if len(sys.argv) < 2:
        print("Vui lòng chọn chế độ chạy!")
        print("1. Chạy Camera Server:  python main.py server")
        print("2. Chạy Spark Client:   python main.py client")
        sys.exit(1)

    args = parser.parse_args()

    if args.mode == 'server':
        try:
            run_camera_server()
        except KeyboardInterrupt:
            print("\nĐã dừng Camera Server.")
    elif args.mode == 'client':
        try:
            run_spark_processor()
        except KeyboardInterrupt:
            print("\nĐã dừng Spark Processor.")

if __name__ == "__main__":
    main()