# modules/spark_processor.py
import base64
import numpy as np
import cv2
import os
from pyspark.sql import SparkSession
from libs.background_remover import remove_background # Gọi thư viện của bạn
from libs.tcp_example import config # Lấy cấu hình port

def process_batch_data(batch_df, batch_id):
    """Hàm xử lý cho từng batch dữ liệu nhận được"""
    rows = batch_df.collect()
    print(f"Đang xử lý Batch ID: {batch_id} - Số lượng frame: {len(rows)}")

    if not os.path.exists("output"):
        os.makedirs("output")

    for idx, row in enumerate(rows):
        try:
            b64_str = row['value']
            if not b64_str: continue

            # 1. Decode Base64
            img_bytes = base64.b64decode(b64_str)
            np_arr = np.frombuffer(img_bytes, dtype=np.uint8)
            img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

            # 2. Convert sang RGB cho MediaPipe (vì thư viện của bạn dùng mp.Image)
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

            # 3. Gọi hàm từ thư viện background_remover.py
            processed_img_rgb = remove_background(img_rgb)

            # 4. Convert ngược lại BGR để lưu file bằng OpenCV
            processed_img_bgr = cv2.cvtColor(processed_img_rgb, cv2.COLOR_RGB2BGR)

            # 5. Lưu ảnh
            filename = f"output/frame_{batch_id}_{idx}.jpg"
            cv2.imwrite(filename, processed_img_bgr)
            print(f" >> Đã lưu: {filename}")
            
        except Exception as e:
            print(f"Lỗi xử lý frame: {e}")

def run_spark_processor():
    print("--- KHỞI ĐỘNG MODULE SPARK PROCESSOR ---")
    
    spark = SparkSession.builder \
        .appName("Lab_Background_Remover") \
        .master("local[2]") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("ERROR")

    # Đọc stream từ host/port định nghĩa trong libs/tcp_example.py
    df = spark.readStream \
        .format("socket") \
        .option("host", config.stream_host) \
        .option("port", config.port) \
        .load()

    query = df.writeStream \
        .foreachBatch(process_batch_data) \
        .trigger(processingTime='1 seconds') \
        .start()

    query.awaitTermination()