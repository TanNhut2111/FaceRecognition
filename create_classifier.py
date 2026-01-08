import numpy as np               
from PIL import Image             
import os, cv2                     

# Hàm huấn luyện bộ nhận diện khuôn mặt cho người dùng với tên truyền vào
def train_classifer(name):
    # Tạo đường dẫn đến thư mục chứa ảnh khuôn mặt của người dùng (VD: ./data/nhutnhut/)
    path = os.path.join(os.getcwd() + "/data/" + name + "/")

    faces = []       # Danh sách chứa các ảnh đã xử lý dưới dạng numpy array
    ids = []         # Danh sách chứa ID tương ứng với mỗi ảnh
    labels = []      # Không được sử dụng trong đoạn code này
    pictures = {}    # Biến dùng để lưu danh sách file ảnh (tên file)

    # Duyệt qua thư mục chứa ảnh để lấy tên các file ảnh
    for root, dirs, files in os.walk(path):
        pictures = files  # Gán danh sách file ảnh vào biến pictures

    # Duyệt qua từng file ảnh để xử lý
    for pic in pictures:
        imgpath = path + pic                        # Tạo đường dẫn đầy đủ đến ảnh
        img = Image.open(imgpath).convert('L')      # Mở ảnh và chuyển sang ảnh xám (grayscale)
        imageNp = np.array(img, 'uint8')            # Chuyển ảnh sang mảng số numpy kiểu uint8 (giá trị từ 0–255)

        id = int(pic.split(name)[0])                # Lấy ID từ tên file (VD: "1nhutnhut.jpg" => id = 1)
                                                    # Tách tên theo 'name' => ['1', '.jpg'], lấy phần đầu là ID

        faces.append(imageNp)       # Thêm ảnh đã xử lý vào danh sách ảnh
        ids.append(id)              # Thêm ID tương ứng vào danh sách ID

    ids = np.array(ids)             # Chuyển danh sách ID thành numpy array để huấn luyện

    # Tạo bộ nhận diện khuôn mặt sử dụng thuật toán LBPH (Local Binary Patterns Histogram)
    clf = cv2.face.LBPHFaceRecognizer_create()

    # Huấn luyện mô hình với ảnh và ID
    clf.train(faces, ids)

    # Lưu mô hình đã huấn luyện vào file XML trong thư mục ./data/classifiers/
    clf.write("./data/classifiers/" + name + "_classifier.xml")
    