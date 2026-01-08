from setuptools import setup
import os

APP = ['app-gui.py']

# Lấy tất cả file .xml trong thư mục data
xml_files = [os.path.join('data', f) for f in os.listdir('data') if f.endswith('.xml')]

# Lấy tất cả file trong thư mục data/classifiers
classifiers_folder = 'data/classifiers'
classifier_files = [
    os.path.join('data/classifiers', f)
    for f in os.listdir(classifiers_folder)
    if os.path.isfile(os.path.join(classifiers_folder, f))
]

DATA_FILES = [
    'icon.ico',
    'homepagepic.png',
    'nameslist.txt',
    'requirements.txt',
] + xml_files + classifier_files

OPTIONS = {
    'argv_emulation': True,
    'iconfile': 'icon.ico',
    'packages': ['cv2', 'tkinter', 'PIL', 'os', 'numpy'],
    'includes': ['Detector', 'create_dataset', 'create_classifier'],
}

setup(
    app=APP,
    name="FaceRecognitionApp",
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)