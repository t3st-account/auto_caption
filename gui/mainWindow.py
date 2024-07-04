import sys
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, 
                            QPushButton, QLabel, QTextBrowser,
                            QFileDialog, QHBoxLayout, QProgressBar, 
                            QMessageBox, QComboBox)
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt, QThread, pyqtSignal, pyqtSlot
import webbrowser
import asyncio
import base64
import llm.llm as L

class Worker(QThread):
    result = pyqtSignal(str)

    def __init__(self, encoded_image, language):
        self.llava = L.CaptionGen()
        super().__init__()
        self.encoded_image = encoded_image
        self.language = language

    @pyqtSlot()
    def run(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        description = loop.run_until_complete(self.llava.generate_caption(self.encoded_image, self.language))
        self.result.emit(description)

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        # Main layout
        layout = QVBoxLayout()

        # Header
        self.header_label = QLabel('AI Image Description Tool', self)
        self.header_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.header_label)

        # Image Display
        self.image_label = QLabel('No image loaded', self)
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setFixedSize(400, 300)
        layout.addWidget(self.image_label)

        # Language Selection
        self.language_selector = QComboBox(self)
        self.language_selector.addItems(["English", "German", "Spanish", "French", "Chinese"])
        layout.addWidget(self.language_selector)

        # Description Area
        self.description_area = QTextBrowser(self)
        self.description_area.setReadOnly(True)
        self.description_area.setOpenExternalLinks(True)  # Let QTextBrowser handle links
        self.description_area.anchorClicked.connect(self.handle_link_click)
        layout.addWidget(self.description_area)
        
        
        # Buttons
        button_layout = QHBoxLayout()
        self.upload_button = QPushButton('Upload Image', self)
        self.upload_button.setEnabled(False)
        self.upload_button.clicked.connect(self.upload_image)
        button_layout.addWidget(self.upload_button)

        self.generate_button = QPushButton('Generate Description', self)
        self.generate_button.clicked.connect(self.generate_description)
        self.generate_button.setEnabled(False)
        button_layout.addWidget(self.generate_button)

        self.save_button = QPushButton('Save Description', self)
        self.save_button.clicked.connect(self.save_description)
        self.save_button.setEnabled(False)
        button_layout.addWidget(self.save_button)

        layout.addLayout(button_layout)

        # Progress Bar
        self.progress_bar = QProgressBar(self)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        self.setLayout(layout)
        self.setWindowTitle('AI Image Description Tool')
        self.setGeometry(100, 100, 600, 500)


        # Call test_ollama and set the result as initial text
        state = L.CaptionGen.test_ollama() 
        if state == 1:
            self.description_area.setHtml('Make sure Ollama is INSTALLED and RUNNING!<br> You can get Ollama from <a href="https://ollama.ai">https://ollama.ai</a>')
        elif state == 2:
            self.description_area.setHtml('Model llava not found!<br> You can get llava from <a href="https://ollama.com/library/llava">https://ollama.com/library/llava</a>')
        elif state == 0: 
            self.upload_button.setEnabled(True)
            self.description_area.setHtml('Wellcome to image captioning! <br>Model llava found!')
        
        
        self.show()

    def handle_link_click(self, url):
        webbrowser.open(url.toString())

    def upload_image(self):
        options = QFileDialog.Options()
        fileName, _ = QFileDialog.getOpenFileName(self, "Open Image File", "", 
                                                  "Image Files (*.png *.jpg *.bmp);;All Files (*)", options=options)
        if fileName:
            self.image_path = fileName

            pixmap = QPixmap(fileName)
            self.image_label.setPixmap(pixmap.scaled(self.image_label.width(), 
                                                     self.image_label.height(), Qt.KeepAspectRatio))
            self.description_area.setText("")
            self.progress_bar.setValue(0)

            with open(fileName, "rb") as image_file:
                self.encoded_image = base64.b64encode(image_file.read())

            # Enable the generate button since an image is loaded
            self.generate_button.setEnabled(True)
            self.save_button.setEnabled(False)

    def generate_description(self):
        if hasattr(self, 'image_path'):
            self.progress_bar.setValue(0)
            self.progress_bar.setValue(10)  # Initial progress

            language = self.language_selector.currentText()
            self.worker = Worker(self.encoded_image, language)
            self.worker.result.connect(self.handle_result)
            self.worker.start()

            self.progress_bar.setValue(50)  # Simulate some progress
            self.description_area.setText("Generating description...")
        else:
            QMessageBox.warning(self, "Warning", "Please upload an image first.")

    def handle_result(self, description):
        self.description_area.setText(description)
        self.progress_bar.setValue(100)
        # Enable the save button since a description is available
        self.save_button.setEnabled(True)

    def save_description(self):
        if self.description_area.toPlainText():
            options = QFileDialog.Options()
            fileName, _ = QFileDialog.getSaveFileName(self, "Save Description", "", 
                                                      "Text Files (*.txt);;All Files (*)", options=options)
            if fileName:
                with open(fileName, 'w') as file:
                    file.write(self.description_area.toPlainText())
        else:
            QMessageBox.warning(self, "Warning", "There is no description to save.")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    main_window = MainWindow()
    sys.exit(app.exec_())
