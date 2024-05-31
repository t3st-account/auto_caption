import gui.mainWindow as w
import sys
import sys



if __name__ == '__main__':
    app = w.QApplication(sys.argv)
    window = w.MainWindow()
    sys.exit(app.exec_())