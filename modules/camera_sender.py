# File: modules/camera_sender.py

import cv2
import base64
import time
from libs.tcp_example import connectTCP

def run_camera_server(): 
    print("--- KHỞI ĐỘNG MODULE CAMERA SERVER ---")
    
    try:
        connection = connectTCP()
    except Exception as e:
        print(f"Lỗi khởi tạo socket: {e}")
        return

    # 2. Mở Camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Không thể mở camera. Hãy kiểm tra lại thiết bị.")
        return
        
    print("Đã mở camera. Bắt đầu gửi dữ liệu...")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Resize để giảm tải mạng
            frame = cv2.resize(frame, (640, 480))

            # Encode ảnh sang Base64
            _, buffer = cv2.imencode('.jpg', frame)
            jpg_as_text = base64.b64encode(buffer).decode('utf-8')

            # Đóng gói: Gửi chuỗi base64 + ký tự xuống dòng
            payload = jpg_as_text + "\n"
            
            connection.send(payload.encode('utf-8'))
            print("Đã gửi 1 frame...")
            time.sleep(0.1) # Giả lập delay

    except BrokenPipeError:
        print("Client (Spark) đã ngắt kết nối.")
    except KeyboardInterrupt:
        print("Dừng server.")
    except Exception as e:
        print(f"Lỗi không mong muốn: {e}")
    finally:
        cap.release()
        try:
            connection.close()
        except:
            pass