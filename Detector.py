import os 
import cv2  
from time import time  
from PIL import Image 
from tkinter import messagebox  

# Định nghĩa hàm chính để chạy nhận diện khuôn mặt
def main_app(name, timeout=5):  # name là tên người, timeout là số giây nhận diện
    classifier_path = f"./data/classifiers/{name}_classifier.xml"  # Đường dẫn đến file nhận diện đã huấn luyện

    # Kiểm tra xem file classifier có tồn tại không
    if not os.path.exists(classifier_path):
        messagebox.showerror("Error", f"File not found: {classifier_path}")  # Hiện hộp thoại báo lỗi
        return  # Thoát hàm

    try:
        # Tải bộ dò khuôn mặt Haarcascade
        face_cascade = cv2.CascadeClassifier('./data/haarcascade_frontalface_default.xml')

        # Kiểm tra xem file Haarcascade có load được không
        if face_cascade.empty():
            messagebox.showerror("Error", "Failed to load haarcascade_frontalface_default.xml!")
            return

        # Tạo mô hình nhận diện khuôn mặt
        recognizer = cv2.face.LBPHFaceRecognizer_create()

        # Đọc dữ liệu huấn luyện từ file XML
        recognizer.read(classifier_path)

    except cv2.error as e:  # Bắt lỗi OpenCV
        messagebox.showerror("Error", f"OpenCV Error: {e}")
        return

    # Mở webcam (camera mặc định)
    cap = cv2.VideoCapture(0)
    pred = False  # Cờ để xác định đã nhận diện đúng hay chưa
    start_time = time()  # Ghi lại thời điểm bắt đầu nhận diện

    while True:
        ret, frame = cap.read()  # Đọc từng frame từ webcam
        if not ret:
            messagebox.showerror("Error", "Unable to access the webcam!")  # Nếu không mở được webcam, báo lỗi
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)  # Chuyển frame sang ảnh xám để nhận diện
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)  # Dò khuôn mặt, trả về danh sách các (x, y, w, h)

        for (x, y, w, h) in faces:  # Duyệt qua từng khuôn mặt phát hiện được
            roi_gray = gray[y:y + h, x:x + w]  # Cắt vùng ảnh chứa khuôn mặt

            try:
                id, confidence = recognizer.predict(roi_gray)  # Dự đoán ai là người trong ảnh
                confidence = 100 - int(confidence)  # Chuyển độ tin cậy sang dạng phần trăm
            except cv2.error as e:  # Nếu lỗi khi dự đoán
                messagebox.showerror("Error", f"Error while predicting face: {e}")
                return

            # Nếu độ tin cậy > 50% thì coi là nhận diện đúng
            if confidence > 50:
                pred = True  # Đánh dấu là đã nhận diện
                text = f'Recognized: {name.upper()}'  # Hiện dòng chữ Recognized kèm tên người
                color = (0, 255, 0)  # Màu xanh lá (RGB) cho khung nhận diện đúng
            else:
                pred = False  # Nhận diện sai
                text = "Unknown Face"  # Hiện dòng chữ Unknown Face
                color = (0, 0, 255)  # Màu đỏ cho khung nhận diện sai

            font = cv2.FONT_HERSHEY_PLAIN  # Chọn font chữ
            frame = cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)  # Vẽ khung quanh mặt
            frame = cv2.putText(frame, text, (x, y - 4), font, 1, color, 1, cv2.LINE_AA)  # Ghi chú thích phía trên

        cv2.imshow("Face Recognition", frame)  # Hiển thị cửa sổ nhận diện

        elapsed_time = time() - start_time  # Tính thời gian đã trôi qua
        if elapsed_time >= timeout:  # Nếu hết thời gian cho phép
            break

        if cv2.waitKey(20) & 0xFF == ord('q'):
            break


    cap.release()  # Giải phóng webcam
    cv2.destroyAllWindows()  # Đóng toàn bộ cửa sổ OpenCV
    return pred
