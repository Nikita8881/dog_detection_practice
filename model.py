from ultralytics import YOLO
import cv2
import numpy as np

# Загружаем предобученную модель YOLOv8 
model = YOLO('yolov8n.pt') 

def detect_dogs(image_bytes):
    """
    Принимает байты изображения, возвращает:
    - обработанное изображение (с рамками)
    - количество обнаруженных собак
    """
    # Конвертируем байты в изображение OpenCV
    np_arr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    results = model(img)

    # Фильтруем только класс "собака" (ID = 16 в COCO)
    dogs = []
    for box in results[0].boxes:
        cls_id = int(box.cls[0])
        if cls_id == 16:  # dog
            dogs.append(box)

    # Рисуем рамки на изображении 
    output_img = results[0].plot()  # рисует все найденные объекты

    return output_img, len(dogs)