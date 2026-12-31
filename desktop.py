import sys
import os
from html import escape
from pathlib import Path

from PySide6.QtCore import QPoint, QSize, Qt, QThread, Signal
from PySide6.QtGui import QAction, QColor, QIcon, QMovie, QPainter, QPen, QPixmap, QPolygon
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QFileDialog,
    QMenu,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from config.settings import NOME_PADRAO
from core.ai import gerar_resposta, salvar_chave_api
from core.memory import (
    carregar_historico,
    carregar_memorias,
    inicializar_banco,
    salvar_mensagem,
)
from core.personality import criar_prompt
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


class RespostaWorker(QThread):
    concluida = Signal(dict)
    falhou = Signal(str)

    def __init__(self, prompt, historico, mensagem):
        super().__init__()
        self.prompt = prompt
        self.historico = historico
        self.mensagem = mensagem

    def run(self):
        try:
            resultado = gerar_resposta(self.prompt, self.historico, self.mensagem)
            self.concluida.emit(resultado)
        except Exception as erro:
            self.falhou.emit(str(erro))


class MascoteClicavel(QLabel):
    clicked = Signal()
    drag_started = Signal(QPoint)
    dragged = Signal(QPoint)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._press_point = None
        self._is_dragging = False

    def mousePressEvent(self, evento):
        if evento.button() == Qt.MouseButton.LeftButton:
            self._press_point = evento.globalPosition().toPoint()
            self._is_dragging = False
            evento.accept()

    def mouseMoveEvent(self, evento):
        if self._press_point is None or not (evento.buttons() & Qt.MouseButton.LeftButton):
            return

        point = evento.globalPosition().toPoint()
        if not self._is_dragging and (point - self._press_point).manhattanLength() >= QApplication.startDragDistance():
            self._is_dragging = True
            self.drag_started.emit(self._press_point)
        if self._is_dragging:
            self.dragged.emit(point)
        evento.accept()

    def mouseReleaseEvent(self, evento):
        if evento.button() == Qt.MouseButton.LeftButton:
            if not self._is_dragging:
                self.clicked.emit()
            self._press_point = None
            self._is_dragging = False
            evento.accept()


class JanelaConversa(QWidget):
    def __init__(self, nome, historico, prompt):
        super().__init__()
        self.nome = nome
        self.historico = historico[-10:]
        self.prompt = prompt
        self.worker = None

        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet("""
            QWidget { background: #171923; color: #f4f4f5; font-size: 14px; }
            QLabel#titulo { font-size: 20px; font-weight: bold; }
            QLabel.balao { background: #292d3e; border-radius: 12px; padding: 10px; }
            QLineEdit { background: #242838; border: 1px solid #41465c; border-radius: 10px; padding: 10px; }
            QPushButton { background: #8b5cf6; border: 0; border-radius: 10px; padding: 10px 14px; font-weight: bold; }
            QPushButton:disabled { background: #51456d; color: #c4bbd5; }
            QScrollArea { border: 0; }
        """)

        layout = QVBoxLayout(self)
        topo = QHBoxLayout()
        voltar = QPushButton("←")
        voltar.setFixedWidth(38)
        voltar.setToolTip("Voltar para a Juma")
        voltar.clicked.connect(self.voltar_ao_mascote)
        icone_juma = QLabel()
        icone_juma.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icone_juma.setFixedSize(90, 90)
        icone_juma.setStyleSheet("background: transparent;")
        self.animacao_icone = QMovie(str(Path(__file__).resolve().parent / "assets" / "juma-avatar.gif"))
        self.animacao_icone.setScaledSize(QSize(90, 90))
        icone_juma.setMovie(self.animacao_icone)
        self.animacao_icone.start()
        minimizar = QPushButton("—")
        minimizar.setFixedWidth(38)
        minimizar.setToolTip("Minimizar para a bandeja")
        minimizar.clicked.connect(self.recolher)
        topo.addWidget(voltar)
        topo.addStretch(1)
        topo.addWidget(icone_juma)
        topo.addStretch(1)
        topo.addWidget(minimizar)
        layout.addLayout(topo)

        self.area = QScrollArea()
        self.area.setWidgetResizable(True)
        self.mensagens = QWidget()
        self.lista = QVBoxLayout(self.mensagens)
        self.lista.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.area.setWidget(self.mensagens)
        layout.addWidget(self.area)

        entrada = QHBoxLayout()
        self.campo = QLineEdit()
        self.campo.setPlaceholderText("Escreva uma mensagem...")
        self.campo.returnPressed.connect(self.enviar)
        self.botao = QPushButton("Enviar")
        self.botao.clicked.connect(self.enviar)
        entrada.addWidget(self.campo)
        entrada.addWidget(self.botao)
        layout.addLayout(entrada)

        for item in self.historico:
            self.adicionar_balao(
                "Você" if item["role"] == "user" else nome,
                item["content"],
                assistente=item["role"] == "assistant",
            )

    def recolher(self):
        self.window().hide()

    def voltar_ao_mascote(self):
        self.window().mostrar_mascote()

    def adicionar_balao(self, autor, texto, assistente=False):
        balao = QWidget()
        balao.setStyleSheet("QWidget { background: #292d3e; border-radius: 12px; }")
        conteudo = QVBoxLayout(balao)
        conteudo.setContentsMargins(12, 10, 12, 10)
        conteudo.setSpacing(6)

        nome = QLabel(f"<b>{escape(autor)}</b>")
        nome.setTextFormat(Qt.TextFormat.RichText)
        nome.setStyleSheet("background: transparent;")
        corpo = QLabel(escape(texto).replace(chr(10), "<br>"))
        corpo.setWordWrap(True)
        corpo.setTextFormat(Qt.TextFormat.RichText)
        corpo.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
            | Qt.TextInteractionFlag.TextSelectableByKeyboard
        )
        corpo.setStyleSheet("background: transparent;")
        conteudo.addWidget(nome)
        conteudo.addWidget(corpo)

        if assistente:
            acoes = QHBoxLayout()
            acoes.addStretch(1)
            copiar = QPushButton("Copiar")
            copiar.setStyleSheet("QPushButton { padding: 6px 10px; }")
            copiar.clicked.connect(
                lambda _=False, mensagem=texto: QApplication.clipboard().setText(mensagem)
            )
            documento = QPushButton("Documento")
            documento.setStyleSheet("QPushButton { padding: 6px 10px; }")
            documento.clicked.connect(
                lambda _=False, mensagem=texto: self.salvar_documento(mensagem)
            )
            acoes.addWidget(copiar)
            acoes.addWidget(documento)
            conteudo.addLayout(acoes)

        self.lista.addWidget(balao)
        self.area.verticalScrollBar().setValue(self.area.verticalScrollBar().maximum())

    def salvar_documento(self, texto):
        filtros = "PDF (*.pdf);;Documento Word (*.docx);;Texto simples (*.txt)"
        caminho, filtro = QFileDialog.getSaveFileName(
            self, "Salvar resposta", "resposta_juma", filtros
        )
        if not caminho:
            return

        extensao = ".pdf" if filtro.startswith("PDF") else ".docx" if filtro.startswith("Documento Word") else ".txt"
        destino = Path(caminho)
        if destino.suffix.lower() != extensao:
            destino = destino.with_suffix(extensao)

        try:
            if extensao == ".docx":
                documento = Document()
                for paragrafo in texto.split("\n\n"):
                    documento.add_paragraph(paragrafo)
                documento.save(destino)
            elif extensao == ".pdf":
                pdf = SimpleDocTemplate(
                    str(destino),
                    pagesize=A4,
                    leftMargin=20 * mm,
                    rightMargin=20 * mm,
                    topMargin=18 * mm,
                    bottomMargin=18 * mm,
                )
                estilo = getSampleStyleSheet()["BodyText"]
                blocos = []
                for linha in texto.splitlines():
                    blocos.append(Paragraph(escape(linha) or "&nbsp;", estilo) if linha.strip() else Spacer(1, 8))
                pdf.build(blocos)
            else:
                destino.write_text(texto, encoding="utf-8")
        except Exception as erro:
            QMessageBox.warning(self, "Não foi possível salvar", str(erro))
        else:
            QMessageBox.information(self, "Documento salvo", str(destino))

    def enviar(self):
        mensagem = self.campo.text().strip()
        if not mensagem or (self.worker and self.worker.isRunning()):
            return

        self.campo.clear()
        self.adicionar_balao("Você", mensagem)
        self.botao.setEnabled(False)
        self.campo.setEnabled(False)

        contexto = self.prompt
        memorias = carregar_memorias()
        if memorias:
            contexto += "\n\nInformações importantes sobre o usuário:\n"
            contexto += "".join(f"- {categoria}: {informacao}\n" for categoria, informacao in memorias)

        historico_envio = self.historico[-10:]
        self.worker = RespostaWorker(contexto, historico_envio, mensagem)
        self.worker.concluida.connect(lambda resultado: self.finalizar(mensagem, resultado))
        self.worker.falhou.connect(lambda erro: self.mostrar_erro(erro, mensagem))
        self.worker.start()

    def finalizar(self, mensagem, resultado):
        resposta = resultado.get("texto") or "Não consegui montar uma resposta desta vez."
        salvar_mensagem("user", mensagem)
        salvar_mensagem("assistant", resposta)
        self.historico.extend([
            {"role": "user", "content": mensagem},
            {"role": "assistant", "content": resposta},
        ])
        self.historico = self.historico[-10:]
        self.adicionar_balao(self.nome, resposta, assistente=True)
        self.botao.setEnabled(True)
        self.campo.setEnabled(True)
        self.campo.setFocus()

    def mostrar_erro(self, erro, mensagem=None):
        if "401" in erro or "invalid_api_key" in erro.lower():
            if solicitar_chave_api(self):
                self.campo.setText(mensagem or "")
                self.adicionar_balao(
                    self.nome,
                    "Chave atualizada. A mensagem voltou para o campo; pressione Enter para tentar novamente.",
                )
                self.botao.setEnabled(True)
                self.campo.setEnabled(True)
                self.campo.setFocus()
                return
        self.adicionar_balao(self.nome, f"Não consegui falar com a API agora: {erro}")
        self.botao.setEnabled(True)
        self.campo.setEnabled(True)


class Mascote(QWidget):
    def __init__(self, nome, historico, prompt):
        super().__init__()
        self.ponto_pe = None
        self._inicio_arrasto_cursor = None
        self._inicio_arrasto_pe = None
        self.setWindowTitle(nome)
        self.setWindowFlags(
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(140, 140)

        self.paginas = QStackedWidget(self)
        self.paginas.setStyleSheet("QStackedWidget { background: transparent; border: 0; }")
        self.pagina_pet = QWidget()
        self.pagina_pet.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(self.pagina_pet)
        layout.setContentsMargins(0, 0, 0, 0)
        gato = MascoteClicavel()
        gato.setAlignment(Qt.AlignmentFlag.AlignCenter)
        gato.setCursor(Qt.CursorShape.PointingHandCursor)
        gato.setToolTip(f"Clique para conversar com {nome}")
        arte = Path(__file__).resolve().parent / "assets" / "juma.gif"
        self.animacao = QMovie(str(arte))
        self.animacao.setScaledSize(QSize(140, 140))
        gato.setMovie(self.animacao)
        self.animacao.start()
        gato.clicked.connect(self.mostrar_conversa)
        gato.drag_started.connect(self.iniciar_arrasto)
        gato.dragged.connect(self.arrastar)
        layout.addWidget(gato)
        self.conversa = JanelaConversa(nome, historico, prompt)
        self.paginas.addWidget(self.pagina_pet)
        self.paginas.addWidget(self.conversa)
        janela_layout = QVBoxLayout(self)
        janela_layout.setContentsMargins(0, 0, 0, 0)
        janela_layout.addWidget(self.paginas)

    def mostrar_conversa(self):
        self.paginas.setCurrentWidget(self.conversa)
        self.setFixedSize(520, 680)
        self.posicionar_pelo_pe()
        self.show()
        self.raise_()
        self.activateWindow()

    def mostrar_mascote(self):
        self.paginas.setCurrentWidget(self.pagina_pet)
        self.setFixedSize(140, 140)
        self.posicionar_pelo_pe()

    def ancorar_no_canto(self):
        tela = QApplication.primaryScreen()
        if tela:
            area = tela.availableGeometry()
            margem = 18
            self.ponto_pe = QPoint(
                area.right() - margem - self.width() // 2 + 1,
                area.bottom() - margem + 1,
            )
            self.posicionar_pelo_pe()

    def posicionar_pelo_pe(self):
        if self.ponto_pe is None:
            self.ancorar_no_canto()
            return

        if self.paginas.currentWidget() is self.conversa:
            x = self.ponto_pe.x() + 70 - self.width()
            y = self.ponto_pe.y() - self.height()
            tela = QApplication.primaryScreen()
            if tela:
                area = tela.availableGeometry()
                x = max(area.left(), min(x, area.right() - self.width() + 1))
                y = max(area.top(), min(y, area.bottom() - self.height() + 1))
        else:
            x = self.ponto_pe.x() - self.width() // 2
            y = self.ponto_pe.y() - self.height()
        self.move(x, y)

    def iniciar_arrasto(self, cursor):
        self._inicio_arrasto_cursor = cursor
        self._inicio_arrasto_pe = self.ponto_pe

    def arrastar(self, cursor):
        if self._inicio_arrasto_cursor is None or self._inicio_arrasto_pe is None:
            return
        delta = cursor - self._inicio_arrasto_cursor
        ponto = self._inicio_arrasto_pe + delta
        tela = QApplication.primaryScreen()
        if tela:
            area = tela.availableGeometry()
            x_min = area.left() + self.width() // 2
            x_max = area.right() - self.width() // 2 + 1
            y_min = area.top() + self.height()
            y_max = area.bottom() + 1
            ponto.setX(max(x_min, min(ponto.x(), x_max)))
            ponto.setY(max(y_min, min(ponto.y(), y_max)))
        self.ponto_pe = ponto
        self.posicionar_pelo_pe()


def criar_icone():
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(QPen(QColor("#a78bfa"), 3))
    painter.setBrush(QColor("#242234"))
    painter.drawPolygon(QPolygon([QPoint(13, 27), QPoint(17, 7), QPoint(29, 20)]))
    painter.drawPolygon(QPolygon([QPoint(35, 20), QPoint(47, 7), QPoint(51, 27)]))
    painter.drawEllipse(10, 15, 44, 42)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#c4b5fd"))
    painter.drawEllipse(21, 32, 6, 7)
    painter.drawEllipse(37, 32, 6, 7)
    painter.setBrush(QColor("#a78bfa"))
    painter.drawEllipse(29, 42, 6, 5)
    painter.end()
    return QIcon(pixmap)


def solicitar_chave_api(parent=None):
    chave, aceitou = QInputDialog.getText(
        parent,
        "Chave da Groq",
        "Informe sua chave ativa da API Groq:",
        QLineEdit.EchoMode.Password,
    )
    if not aceitou or not chave.strip():
        return False

    chave = chave.strip()
    os.environ["GROQ_API_KEY"] = chave
    try:
        salvar_chave_api(chave)
    except OSError as erro:
        QMessageBox.warning(
            parent,
            "Não foi possível salvar a chave",
            f"A chave será usada nesta sessão, mas não foi salva:\n{erro}",
        )
    return True


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("NEXUS AI")
    app.setQuitOnLastWindowClosed(False)

    if not os.getenv("GROQ_API_KEY"):
        if not solicitar_chave_api():
            sys.exit(0)

    nome, aceitou = QInputDialog.getText(
        None,
        "Nome do assistente",
        "Como você quer chamar seu assistente?",
        text=NOME_PADRAO,
    )
    if not aceitou:
        sys.exit(0)
    nome = nome.strip() or NOME_PADRAO

    inicializar_banco()

    historico = carregar_historico()
    mascote = Mascote(nome, historico, criar_prompt(nome))

    bandeja = QSystemTrayIcon(criar_icone(), app)
    bandeja.setToolTip(f"{nome} — clique para conversar")
    menu = QMenu()
    abrir = QAction(f"Conversar com {nome}", menu)
    abrir.triggered.connect(mascote.mostrar_conversa)
    alterar_chave = QAction("Alterar chave da Groq", menu)
    alterar_chave.triggered.connect(lambda _=False: solicitar_chave_api())
    sair = QAction("Sair", menu)
    sair.triggered.connect(app.quit)
    menu.addAction(abrir)
    menu.addAction(alterar_chave)
    menu.addSeparator()
    menu.addAction(sair)
    bandeja.setContextMenu(menu)

    def ativar_bandeja(motivo):
        if motivo == QSystemTrayIcon.ActivationReason.Trigger:
            if mascote.isVisible():
                mascote.hide()
            else:
                mascote.mostrar_mascote()
                mascote.show()
        elif motivo == QSystemTrayIcon.ActivationReason.DoubleClick:
            mascote.mostrar_mascote()
            mascote.show()

    bandeja.activated.connect(ativar_bandeja)
    bandeja.show()
    mascote.ancorar_no_canto()
    mascote.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
