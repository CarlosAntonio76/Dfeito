import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, qApp, QStyle, QAction, QMessageBox
from PyQt5.QtGui import QIcon, QCursor, QPixmap

#from jmmenu import Jmenu
import hashlib
from locale import setlocale, LC_ALL
import datetime
from datetime import date
from calendar import mdays
#from datetime import date, datetime
import jm

import pymysql.cursors
from contextlib import contextmanager

setlocale(LC_ALL, '')

@contextmanager
def conecta():
    conexao = pymysql.connect(
        host='localhost',
        user='root',
        password='jmcp@mundial123',
        db='jmcp',  # Nome do banco
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

    try:
        yield conexao
    finally:
        conexao.close()

UsuarioLogado = False

class JmcLogin(QMainWindow, jm.Ui_MainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        super().setupUi(self)

        self.cont = 3
        
        self.msgBox = QMessageBox(self)
        self.setFixedSize(734, 396)

        self.btnOk.clicked.connect(self.ChecaUsuario)
        self.btnSair.clicked.connect(self.sair)

        self.labelSaudacao.setText(self.Saudacao())
        self.labelData.setText(self.MostraData())

        self.inputUsuario.setFocus()
        self.inputSenha.setEchoMode(self.inputSenha.Password)
        self.inputSenha.returnPressed.connect(self.VerificaTentativa)

    def VerificaTentativa(self):
        self.cont -= 1

        if self.cont > 0:
            self.inputUsuario.setFocus()
            self.msgBox.setIcon(QMessageBox.Warning)
            self.msgBox.setWindowTitle('Atenção!')
            self.msgBox.setText(f'Usuário ou senha incorretos!, 'f'Restam #{self.cont} tentativa(s). Máximo: 3')
            self.msgBox.setStandardButtons(QMessageBox.Ok)
            self.msgBox.setDefaultButton(QMessageBox.No)
            ret = self.msgBox.exec_()

        elif self.cont == 0:

            self.msgBox.setIcon(QMessageBox.Warning)
            self.msgBox.setWindowTitle('Atenção!')
            self.msgBox.setText(f'Número de tentativas esgotadas, 'f'#{self.cont}')
            self.msgBox.setStandardButtons(QMessageBox.Ok)
            self.msgBox.setDefaultButton(QMessageBox.No)
            ret = self.msgBox.exec_()

            if ret == self.msgBox.Ok:
                self.close()

    def ChecaUsuario(self):
        with conecta() as conexao:
            with conexao.cursor() as cursor:
                s = ""
                s += "SELECT codusuario, nomeusuario, loginusuario, senhausuario FROM tbusuarios"
                s += " WHERE"
                s += " ("
                s += " loginusuario ='" + self.inputUsuario.text() + "'"
                s += " AND"
                s += " senhausuario = '" + self.inputSenha.text() + "'"
                s += " )"
                cursor.execute(s)
                resultado = cursor.fetchall()

                if not resultado:
                    self.VerificaTentativa()
                else:
                    from jmmenu import Jmenu
                    for x in resultado:
                        codusuario, nomeusuario, loginusuario, senhausuario = x

                        self.NomeUsuario = x[nomeusuario]
                        self.jjm = Jmenu()
                        self.ExibeUsuario()
                        self.jjm.show()
                        self.hide()

    def ExibeUsuario(self):
        return self.jjm.labelNomeusuario.setText(self.NomeUsuario)

    def Saudacao(self):
        hora_atual = datetime.datetime.now().hour

        if hora_atual < 12:
            self.labelsaudacao = "Bom dia!"
        elif 12 <= hora_atual < 18:
            self.labelsaudacao = "Boa tarde!"
        else:
            self.labelsaudacao = "Boa noite!"

        return self.labelsaudacao

    def MostraData(self):
        from datetime import date, datetime
        self.dataAtual = datetime.now()
        self.formatacao1 = self.dataAtual.strftime('%A, %d de %B de %Y')
        return self.formatacao1

    def sair(self):
        sys.exit(0)
        #self.accept()
        #self.destroy()


if __name__ == '__main__':
    j = QApplication(sys.argv)
    jm = JmcLogin()
    jm.show()
    j.exec_()
