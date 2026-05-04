import sys
from PyQt6 import QtWidgets
from frontendd import TVACDashboard 

def main():
    app = QtWidgets.QApplication(sys.argv)
    
    
    ventana = TVACDashboard()
    ventana.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()