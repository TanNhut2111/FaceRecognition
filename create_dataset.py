import cv2          
import os          

# Hàm chụp ảnh từ webcam và lưu ảnh khuôn mặt
def start_capture(name):
        path = "./data/" + name                  # Tạo đường dẫn thư mục lưu ảnh theo tên người dùng
        num_of_images = 0                        # Biến đếm số ảnh đã lưu

        # Tải bộ phân loại Haarcascade để phát hiện khuôn mặt
        detector = cv2.CascadeClassifier("./data/haarcascade_frontalface_default.xml")

        # Tạo thư mục nếu chưa có
        try:
            os.makedirs(path)
        except:
            print('Directory Already Created')   # Nếu thư mục đã tồn tại, thông báo

        vid = cv2.VideoCapture(0)                # Mở webcam (0 là thiết bị mặc định)

        while True:
            ret, img = vid.read()                # Đọc một khung hình từ webcam
            new_img = None
            grayimg = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)     # Chuyển sang ảnh xám

            # Dò khuôn mặt trong ảnh xám
            face = detector.detectMultiScale(image=grayimg, scaleFactor=1.1, minNeighbors=5)

            for x, y, w, h in face:              # Với mỗi khuôn mặt tìm được
                cv2.rectangle(img, (x, y), (x+w, y+h), (0, 0, 0), 2)              # Vẽ khung quanh mặt
                cv2.putText(img, "Face Detected", (x, y-5), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255))
                cv2.putText(img, str(str(num_of_images)+" images captured"), (x, y+h+20),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255))
                new_img = img[y:y+h, x:x+w]       # Cắt phần ảnh chứa khuôn mặt

            cv2.imshow("Face Detection", img)     # Hiển thị ảnh có vẽ khung khuôn mặt
            key = cv2.waitKey(1) & 0xFF           # Đợi phím bấm

            try:
                # Lưu ảnh khuôn mặt đã cắt với tên dạng: 0name.jpg, 1name.jpg, ...
                cv2.imwrite(str(path+"/"+str(num_of_images)+name+".jpg"), new_img)
                num_of_images += 1
            except:
                pass

            # Thoát nếu nhấn "q", ESC, hoặc đã chụp > 300 ảnh
            if key == ord("q") or key == 27 or num_of_images > 300:
                break

        cv2.destroyAllWindows()       # Đóng cửa sổ hiển thị
        return num_of_images          # Trả về số ảnh đã lưu
