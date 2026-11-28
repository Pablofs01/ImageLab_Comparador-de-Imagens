import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import time

import cv2
import numpy as np
from PIL import Image, ImageTk

from src.comparison import compare_images, make_report


class ImageComparatorApp:
    # Paleta visual da aplicação
    BG = "#101827"
    PANEL = "#182437"
    PANEL_ALT = "#1E2D43"
    BORDER = "#2C3E57"
    TEXT = "#F3F6FC"
    MUTED = "#9EADC2"
    ACCENT = "#48A7F8"
    GREEN = "#38C99A"
    RED = "#F06B72"
    YELLOW = "#F4C95D"

    def __init__(self, root):
        self.root = root
        self.root.title("ImageLab | Comparador de Imagens")
        self.root.geometry("1440x900")
        self.root.minsize(980, 680)
        self.root.configure(bg=self.BG)

        self.a = self.b = self.path_a = self.path_b = self.result = None
        self.photos = [None, None, None, None, None]
        self.preview_images = [None, None, None, None, None]
        self.preview_frames = []
        self.threshold = tk.IntVar(value=25)
        self.morph = tk.BooleanVar(value=True)

        self._configure_style()
        self._ui()

    def _configure_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Dark.TCombobox",
            fieldbackground=self.PANEL_ALT,
            background=self.PANEL_ALT,
            foreground=self.TEXT,
            arrowcolor=self.TEXT,
            bordercolor=self.BORDER,
            lightcolor=self.BORDER,
            darkcolor=self.BORDER,
            padding=6,
        )
        style.map(
            "Dark.TCombobox",
            fieldbackground=[("readonly", self.PANEL_ALT)],
            foreground=[("readonly", self.TEXT)],
            selectbackground=[("readonly", self.PANEL_ALT)],
            selectforeground=[("readonly", self.TEXT)],
        )
        style.configure(
            "Blue.Horizontal.TScale",
            background=self.PANEL,
            troughcolor=self.BORDER,
            sliderthickness=16,
        )
        style.configure(
            "Dark.TCheckbutton",
            background=self.PANEL,
            foreground=self.TEXT,
            font=("Segoe UI", 9),
        )
        style.map("Dark.TCheckbutton", background=[("active", self.PANEL)])

    def _card(self, parent, padding=14, bg=None):
        return tk.Frame(
            parent,
            bg=bg or self.PANEL,
            highlightthickness=1,
            highlightbackground=self.BORDER,
            bd=0,
            padx=padding,
            pady=padding,
        )

    def _button(self, parent, text, command, kind="secondary"):
        colors = {
            "primary": (self.ACCENT, "#071727", "#68B8FF"),
            "secondary": (self.PANEL_ALT, self.TEXT, "#2A3D57"),
            "success": (self.GREEN, "#06251D", "#57DDB2"),
        }
        bg, fg, active = colors[kind]
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=active,
            activeforeground=fg,
            relief="flat",
            bd=0,
            padx=13,
            pady=9,
            cursor="hand2",
            font=("Segoe UI", 9, "bold"),
            highlightthickness=0,
        )

    def _ui(self):
        # Área rolável: mantém métricas e resultados acessíveis em telas menores.
        viewport = tk.Frame(self.root, bg=self.BG)
        viewport.pack(fill="both", expand=True)
        canvas = tk.Canvas(viewport, bg=self.BG, highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(viewport, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        shell = tk.Frame(canvas, bg=self.BG)
        window_id = canvas.create_window((0, 0), window=shell, anchor="nw")

        def update_scroll_region(_event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def fit_content_width(event):
            canvas.itemconfigure(window_id, width=event.width)

        shell.bind("<Configure>", update_scroll_region)
        canvas.bind("<Configure>", fit_content_width)
        canvas.bind_all("<MouseWheel>", lambda event: canvas.yview_scroll(
            int(-event.delta / 120), "units"
        ))
        shell.configure(padx=22, pady=18)

        # Cabeçalho

        header = tk.Frame(shell, bg=self.BG)
        header.pack(fill="x", pady=(0, 16))
        title_area = tk.Frame(header, bg=self.BG)
        title_area.pack(side="left", fill="x", expand=True)

        tk.Label(
            title_area, text="IMAGELAB", bg=self.BG, fg=self.ACCENT,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")
        tk.Label(
            title_area, text="Comparador de imagens", bg=self.BG, fg=self.TEXT,
            font=("Segoe UI", 23, "bold")
        ).pack(anchor="w", pady=(1, 0))
        tk.Label(
            title_area,
            text="Identifique alterações visuais usando técnicas de processamento digital de imagens.",
            bg=self.BG, fg=self.MUTED, font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(3, 0))

        tk.Label(
            header, text="VISÃO COMPUTACIONAL  •  PROJETO ACADÊMICO",
            bg=self.PANEL_ALT, fg=self.MUTED, padx=12, pady=8,
            font=("Segoe UI", 8, "bold")
        ).pack(side="right", anchor="ne", pady=8)

        # Barra de ações
        actions = self._card(shell, padding=12)
        actions.pack(fill="x", pady=(0, 12))
        tk.Label(actions, text="IMAGENS DE ENTRADA", bg=self.PANEL, fg=self.MUTED,
                 font=("Segoe UI", 8, "bold")).pack(side="left", padx=(2, 12))
        self._button(actions, "＋  Imagem 1", lambda: self.load("a")).pack(side="left", padx=4)
        self._button(actions, "＋  Imagem 2", lambda: self.load("b")).pack(side="left", padx=4)
        self._button(actions, "Comparar agora  →", self.compare, "primary").pack(side="left", padx=(12, 4))
        self._button(actions, "Salvar imagem", self.save_image).pack(side="right", padx=4)
        self._button(actions, "Exportar relatório", self.save_report).pack(side="right", padx=4)

        # Configurações
        config = self._card(shell, padding=14)
        config.pack(fill="x", pady=(0, 12))
        config.columnconfigure(1, weight=1)

        tk.Label(config, text="AJUSTES DA COMPARAÇÃO", bg=self.PANEL, fg=self.TEXT,
                 font=("Segoe UI", 10, "bold")).grid(row=0, column=0, columnspan=6, sticky="w", pady=(0, 12))

        tk.Label(config, text="Sensibilidade / limiar", bg=self.PANEL, fg=self.MUTED,
                 font=("Segoe UI", 9)).grid(row=1, column=0, sticky="w")
        ttk.Scale(config, from_=0, to=100, variable=self.threshold,
                  orient="horizontal", style="Blue.Horizontal.TScale").grid(
                      row=1, column=1, sticky="ew", padx=12
                  )
        self.threshold_label = tk.Label(config, text="25", bg=self.PANEL_ALT, fg=self.ACCENT,
                                        width=4, font=("Segoe UI", 10, "bold"), pady=4)
        self.threshold_label.grid(row=1, column=2, padx=(0, 18))
        self.threshold.trace_add("write", lambda *_: self.threshold_label.config(text=str(self.threshold.get())))

        tk.Label(config, text="Filtro Gaussiano", bg=self.PANEL, fg=self.MUTED,
                 font=("Segoe UI", 9)).grid(row=1, column=3, padx=(4, 8))
        self.kernel = ttk.Combobox(config, values=[1, 3, 5, 7, 9], width=5,
                                   state="readonly", style="Dark.TCombobox")
        self.kernel.set("3")
        self.kernel.grid(row=1, column=4, padx=(0, 18))

        ttk.Checkbutton(config, text="Limpeza morfológica", variable=self.morph,
                        style="Dark.TCheckbutton").grid(row=1, column=5, sticky="e")

        # Status
        status_row = tk.Frame(shell, bg=self.BG)
        status_row.pack(fill="x", pady=(0, 7))
        tk.Label(status_row, text="RESULTADO DA ANÁLISE", bg=self.BG, fg=self.TEXT,
                 font=("Segoe UI", 10, "bold")).pack(side="left")
        self.status = tk.StringVar(value="Aguardando seleção das duas imagens.")
        tk.Label(status_row, textvariable=self.status, bg=self.BG, fg=self.MUTED,
                 font=("Segoe UI", 9)).pack(side="right")

        # Galeria: entradas, resultado, mapa de calor e máscara binária.
        gallery = tk.Frame(shell, bg=self.BG)
        gallery.pack(fill="both", expand=True)
        for col in range(6):
            gallery.columnconfigure(col, weight=1, uniform="gallery")
        gallery.rowconfigure(0, weight=3)
        gallery.rowconfigure(1, weight=2)

        self.labels = []
        self.file_labels = []
        headings = [
            ("01", "Imagem de referência", "ORIGINAL", 0, 2),
            ("02", "Imagem para comparar", "COMPARAÇÃO", 2, 2),
            ("03", "Diferenças detectadas", "SOBREPOSIÇÃO", 4, 2),
            ("04", "Mapa de calor", "INTENSIDADE DAS DIFERENÇAS", 1, 2),
            ("05", "Máscara binária", "REGIÕES CLASSIFICADAS", 3, 2),
        ]
        for i, (number, heading, tag, column, span) in enumerate(headings):
            card = self._card(gallery, padding=10)
            row = 0 if i < 3 else 1
            card.grid(row=row, column=column, columnspan=span, sticky="nsew",
                      padx=6, pady=5)
            top = tk.Frame(card, bg=self.PANEL)
            top.pack(fill="x", pady=(0, 8))
            tk.Label(top, text=number, bg=self.PANEL_ALT, fg=self.ACCENT,
                     font=("Segoe UI", 9, "bold"), padx=8, pady=5).pack(side="left")
            title_box = tk.Frame(top, bg=self.PANEL)
            title_box.pack(side="left", padx=8)
            tk.Label(title_box, text=heading, bg=self.PANEL, fg=self.TEXT,
                     font=("Segoe UI", 9, "bold")).pack(anchor="w")
            tk.Label(title_box, text=tag, bg=self.PANEL, fg=self.MUTED,
                     font=("Segoe UI", 7, "bold")).pack(anchor="w")
            preview_bg = "#0D1522"
            preview = tk.Frame(card, bg=preview_bg, highlightthickness=1,
                               highlightbackground=self.BORDER, height=210)
            preview.pack(fill="both", expand=True)
            preview.pack_propagate(False)
            self.preview_frames.append(preview)
            placeholder = "Selecione uma imagem" if i < 2 else "Execute a comparação"
            label = tk.Label(preview, text=placeholder, bg=preview_bg,
                             fg=self.MUTED, font=("Segoe UI", 9), compound="center")
            label.pack(fill="both", expand=True, padx=4, pady=4)
            self.labels.append(label)
            preview.bind("<Configure>", lambda event, idx=i: self._refresh_preview(idx))
            filename = tk.Label(card, text="Nenhum arquivo selecionado" if i < 2 else "Aguardando análise",
                                bg=self.PANEL, fg=self.MUTED, font=("Segoe UI", 8), anchor="w")
            filename.pack(fill="x", pady=(8, 0))
            self.file_labels.append(filename)

        # Métricas inferiores
        metrics_title = tk.Frame(shell, bg=self.BG)
        metrics_title.pack(fill="x", pady=(14, 7))
        tk.Label(metrics_title, text="INDICADORES DA COMPARAÇÃO", bg=self.BG, fg=self.TEXT,
                 font=("Segoe UI", 10, "bold")).pack(side="left")
        tk.Label(metrics_title, text="Valores calculados após a análise", bg=self.BG, fg=self.MUTED,
                 font=("Segoe UI", 8)).pack(side="right")

        metrics = tk.Frame(shell, bg=self.BG)
        metrics.pack(fill="x")
        for i in range(5):
            metrics.columnconfigure(i, weight=1, uniform="metrics")
        self.metric_vars = [tk.StringVar(value="—") for _ in range(5)]
        metric_names = ["SSIM / SIMILARIDADE", "ÁREA DIFERENTE", "ERRO QUADRÁTICO MÉDIO", "TEMPO DE PROCESSAMENTO", "CONTORNOS"]
        metric_colors = [self.GREEN, self.RED, self.YELLOW, self.ACCENT, self.ACCENT]
        for i in range(5):
            box = self._card(metrics, padding=11)
            box.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 5, 0 if i == 3 else 5))
            tk.Label(box, text=metric_names[i], bg=self.PANEL, fg=self.MUTED,
                     font=("Segoe UI", 7, "bold")).pack(anchor="w")
            tk.Label(box, textvariable=self.metric_vars[i], bg=self.PANEL,
                     fg=metric_colors[i], font=("Segoe UI", 17, "bold")).pack(anchor="w", pady=(4, 0))

        footer = tk.Frame(shell, bg=self.BG)
        footer.pack(fill="x", pady=(10, 0))
        tk.Label(footer, text="LEGENDA", bg=self.BG, fg=self.MUTED,
                 font=("Segoe UI", 8, "bold")).pack(side="left")
        tk.Label(footer, text="  ●  Diferenças em vermelho", bg=self.BG, fg=self.RED,
                 font=("Segoe UI", 8)).pack(side="left", padx=8)
        tk.Label(footer, text="  ●  Contornos em amarelo", bg=self.BG, fg=self.YELLOW,
                 font=("Segoe UI", 8)).pack(side="left", padx=8)
        tk.Label(footer, text="  ●  Mapa de calor: azul → vermelho", bg=self.BG, fg=self.MUTED,
                 font=("Segoe UI", 8)).pack(side="left", padx=8)
        tk.Label(footer, text="ImageLab • Python + OpenCV", bg=self.BG, fg=self.MUTED,
                 font=("Segoe UI", 8)).pack(side="right")

    def read_image(self, path):
        data = np.fromfile(str(path), dtype=np.uint8)
        image = cv2.imdecode(data, cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError("Arquivo inválido ou formato de imagem não suportado.")
        return image

    def load(self, which):
        path = filedialog.askopenfilename(
            title="Selecione uma imagem",
            filetypes=[("Imagens", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff")]
        )
        if not path:
            return
        try:
            image = self.read_image(path)
        except Exception as exc:
            messagebox.showerror("Erro ao abrir imagem", str(exc))
            return

        if which == "a":
            self.a, self.path_a = image, path
            self.show(0, image)
            self.file_labels[0].config(text=Path(path).name, fg=self.TEXT)
        else:
            self.b, self.path_b = image, path
            self.show(1, image)
            self.file_labels[1].config(text=Path(path).name, fg=self.TEXT)

        self.result = None
        for index, hint in ((2, "Clique em Comparar agora"), (3, "Mapa de calor"), (4, "Máscara binária")):
            self.placeholder(index, hint)
        for index in (2, 3, 4):
            self.file_labels[index].config(text="Aguardando comparação", fg=self.MUTED)
        for var in self.metric_vars:
            var.set("—")
        self.status.set("Imagem carregada: " + Path(path).name)

    def placeholder(self, index, text):
        self.labels[index].configure(image="", text=text)
        self.photos[index] = None
        self.preview_images[index] = None

    def show(self, index, image):
        # Mantém a imagem original e refaz a prévia quando o painel redimensiona.
        self.preview_images[index] = image.copy()
        self._refresh_preview(index)

    def _refresh_preview(self, index):
        image = self.preview_images[index]
        if image is None:
            return
        frame = self.preview_frames[index]
        available_w = max(80, frame.winfo_width() - 18)
        available_h = max(80, frame.winfo_height() - 18)
        h, w = image.shape[:2]
        scale = min(available_w / w, available_h / h)
        new_w, new_h = max(1, int(w * scale)), max(1, int(h * scale))
        interpolation = cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR
        resized = cv2.resize(image, (new_w, new_h), interpolation=interpolation)
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        photo = ImageTk.PhotoImage(Image.fromarray(rgb))
        self.labels[index].configure(image=photo, text="")
        self.photos[index] = photo

    def compare(self):
        if self.a is None or self.b is None:
            messagebox.showwarning("Imagens ausentes", "Selecione as duas imagens antes de comparar.")
            return
        try:
            started = time.perf_counter()
            self.result = compare_images(
                self.a, self.b, int(self.threshold.get()),
                int(self.kernel.get()), self.morph.get()
            )
            elapsed = time.perf_counter() - started
            self.result["elapsed_seconds"] = elapsed
        except Exception as exc:
            messagebox.showerror("Erro na comparação", str(exc))
            return

        r = self.result
        self.show(2, r["overlay"])
        self.show(3, r["heatmap"])
        self.show(4, cv2.cvtColor(r["mask"], cv2.COLOR_GRAY2BGR))
        self.file_labels[2].config(text="Vermelho: diferenças • Amarelo: contornos", fg=self.YELLOW)
        self.file_labels[3].config(text="Azul: menor • Vermelho: maior diferença", fg=self.MUTED)
        self.file_labels[4].config(text=f"{r['different_pixels']:,} pixels marcados", fg=self.MUTED)
        values = [
            f"{r['similarity']:.2f}%",
            f"{r['different_percent']:.2f}%",
            f"{r['mse']:.2f}",
            f"{elapsed * 1000:.1f} ms",
            str(r["contour_count"]),
        ]
        for var, value in zip(self.metric_vars, values):
            var.set(value)
        self.status.set(
            f"Análise concluída • {r['different_pixels']:,} pixels diferentes "
            f"de {r['total_pixels']:,}"
        )

    def save_image(self):
        if self.result is None:
            messagebox.showinfo("Sem resultado", "Faça uma comparação primeiro.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("Imagem PNG", "*.png"), ("Imagem JPEG", "*.jpg")]
        )
        if not path:
            return
        ext = Path(path).suffix.lower() or ".png"
        ok, encoded = cv2.imencode(ext, self.result["overlay"])
        if not ok:
            messagebox.showerror("Erro", "Não foi possível preparar a imagem para salvar.")
            return
        try:
            encoded.tofile(path)
            messagebox.showinfo("Imagem salva", f"Resultado salvo em:\\n{path}")
        except OSError as exc:
            messagebox.showerror("Erro ao salvar", str(exc))

    def save_report(self):
        if self.result is None:
            messagebox.showinfo("Sem relatório", "Faça uma comparação primeiro.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Relatório de texto", "*.txt")]
        )
        if not path:
            return
        report = make_report(
            self.result, self.path_a, self.path_b,
            self.threshold.get(), self.kernel.get(), self.morph.get()
        )
        Path(path).write_text(report, encoding="utf-8")
        messagebox.showinfo("Relatório exportado", f"Relatório salvo em:\\n{path}")


if __name__ == "__main__":
    window = tk.Tk()
    ImageComparatorApp(window)
    window.mainloop()
