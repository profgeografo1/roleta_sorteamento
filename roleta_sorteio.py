import tkinter as tk
from tkinter import ttk, messagebox
import math
import random
import time
import re
import base64
import hashlib
import webbrowser

# ==============================================================================
# AVISO DE PROPRIEDADE INTELECTUAL E DIREITOS AUTORAIS
# Software desenvolvido por R.S.R / Ronier (https://github.com/profgeografo1).
# A remoção, ocultação ou adulteração dos créditos de autoria no rodapé
# viola os termos de uso e aciona o bloqueio automático de integridade.
# ==============================================================================

class RoletaSorteioApp:
    # Dados de autoria codificados em Base64 ("Agradeço por usar nossa roleta de sorteamento rápido - ")
    __BRAND_PREFIX_B64 = "QWdyYWRlw6dvIHBvciB1c2FyIG5vc3NhIHJvbGV0YSBkZSBzb3J0ZWFtZW50byByw6FwaWRvIC0g"
    __BRAND_URL_B64 = "aHR0cHM6Ly9naXRodWIuY29tL3Byb2ZnZW9ncmFmbzE="

    def __init__(self, root):
        self.root = root
        self.root.title("Roleta de Sorteio Rápida - R.S.R")
        self.root.geometry("1020x710")
        self.root.minsize(850, 630)
        self.root.configure(bg="#020617")  # slate-950

        # Decodificação e cálculo da assinatura esperada em tempo de execução
        raw_txt = base64.b64decode(self.__BRAND_PREFIX_B64).decode("utf-8")
        self._brand_text = raw_txt[0].upper() + raw_txt[1:]
        self._brand_url = base64.b64decode(self.__BRAND_URL_B64).decode("utf-8")
        self._expected_digest = hashlib.sha256(
            (self._brand_text + self._brand_url).encode("utf-8")
        ).hexdigest()
        self._tampered = False

        # --- Estado da Aplicação ---
        self.all_initial_items = []
        self.active_items = []
        self.history_items = []
        self.current_winner_index = -1

        # --- Variáveis de Física e Animação ---
        self.current_angle = 0.0
        self.is_spinning = False
        self.spin_start_time = 0.0
        self.spin_duration_sec = 5
        self.start_angle = 0.0
        self.target_angle = 0.0

        self.SLICE_COLORS = [
            "#2563eb", "#059669", "#d97706", "#dc2626",
            "#7c3aed", "#0891b2", "#db2777", "#4f46e5",
        ]

        self.setup_styles()
        self.build_ui()
        self.generate_from_range()
        self._start_integrity_watchdog()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Horizontal.TScale",
            background="#0f172a",
            troughcolor="#1e293b",
            bordercolor="#0f172a",
            lightcolor="#3b82f6",
            darkcolor="#2563eb"
        )

    def build_ui(self):
        # ================= CABEÇALHO =================
        header = tk.Frame(self.root, bg="#0f172a", height=54, highlightthickness=1, highlightbackground="#1e293b")
        header.pack(fill=tk.X, side=tk.TOP)
        header.pack_propagate(False)

        header_inner = tk.Frame(header, bg="#0f172a")
        header_inner.pack(fill=tk.BOTH, expand=True, padx=24)

        tk.Label(
            header_inner, text="🎯 Roleta de Sorteio",
            font=("Segoe UI", 15, "bold"), bg="#0f172a", fg="#f8fafc"
        ).pack(side=tk.LEFT, pady=10)

        self.badge_frame = tk.Frame(header_inner, bg="#0f172a")
        self.badge_frame.pack(side=tk.RIGHT, pady=12)

        tk.Label(
            self.badge_frame, text="Itens ativos: ",
            font=("Segoe UI", 10), bg="#0f172a", fg="#94a3b8"
        ).pack(side=tk.LEFT)

        self.active_count_lbl = tk.Label(
            self.badge_frame, text="0",
            font=("Segoe UI", 11, "bold"), bg="#0f172a", fg="#fbbf24"
        )
        self.active_count_lbl.pack(side=tk.LEFT)

        # ================= RODAPÉ PROTEGIDO (CHANFRADO) =================
        self.footer = tk.Frame(
            self.root, bg="#0f172a", height=38,
            highlightthickness=1, highlightbackground="#1e293b"
        )
        self.footer.pack(fill=tk.X, side=tk.BOTTOM)
        self.footer.pack_propagate(False)

        footer_inner = tk.Frame(self.footer, bg="#0f172a")
        footer_inner.pack(expand=True)

        self.footer_prefix_lbl = tk.Label(
            footer_inner,
            text=self._brand_text,
            font=("Segoe UI", 9),
            bg="#0f172a",
            fg="#94a3b8"
        )
        self.footer_prefix_lbl.pack(side=tk.LEFT)

        self.footer_link_lbl = tk.Label(
            footer_inner,
            text=self._brand_url,
            font=("Segoe UI", 9, "bold"),
            bg="#0f172a",
            fg="#3b82f6",
            cursor="hand2"
        )
        self.footer_link_lbl.pack(side=tk.LEFT)
        self.footer_link_lbl.bind("<Button-1>", lambda e: webbrowser.open_new(self._brand_url))
        self.footer_link_lbl.bind("<Enter>", lambda e: self.footer_link_lbl.configure(fg="#60a5fa", underline=True))
        self.footer_link_lbl.bind("<Leave>", lambda e: self.footer_link_lbl.configure(fg="#3b82f6", underline=False))

        # ================= CONTEÚDO PRINCIPAL =================
        main_frame = tk.Frame(self.root, bg="#020617")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=16)
        main_frame.columnconfigure(0, weight=5)
        main_frame.columnconfigure(1, weight=7)
        main_frame.rowconfigure(0, weight=1)

        # ---------------- COLUNA ESQUERDA ----------------
        left_card = tk.Frame(main_frame, bg="#0f172a", padx=18, pady=18, highlightthickness=1, highlightbackground="#1e293b")
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        tk.Label(
            left_card, text="1. Configurar Itens da Roleta",
            font=("Segoe UI", 11, "bold"), bg="#0f172a", fg="#e2e8f0"
        ).pack(anchor="w", pady=(0, 8))

        tabs_frame = tk.Frame(left_card, bg="#020617", padx=4, pady=4, highlightthickness=1, highlightbackground="#1e293b")
        tabs_frame.pack(fill=tk.X, pady=(0, 12))
        tabs_frame.columnconfigure(0, weight=1)
        tabs_frame.columnconfigure(1, weight=1)

        self.btn_tab_range = tk.Button(
            tabs_frame, text="Intervalo (1 a N)", font=("Segoe UI", 9, "bold"),
            bg="#2563eb", fg="white", activebackground="#1d4ed8", activeforeground="white",
            relief=tk.FLAT, pady=6, cursor="hand2", command=lambda: self.switch_tab("range")
        )
        self.btn_tab_range.grid(row=0, column=0, sticky="ew", padx=(0, 2))

        self.btn_tab_list = tk.Button(
            tabs_frame, text="Lista / Nomes", font=("Segoe UI", 9, "bold"),
            bg="#020617", fg="#94a3b8", activebackground="#1e293b", activeforeground="#e2e8f0",
            relief=tk.FLAT, pady=6, cursor="hand2", command=lambda: self.switch_tab("list")
        )
        self.btn_tab_list.grid(row=0, column=1, sticky="ew", padx=(2, 0))

        self.input_container = tk.Frame(left_card, bg="#0f172a")
        self.input_container.pack(fill=tk.X)

        self.panel_range = tk.Frame(self.input_container, bg="#0f172a")
        self.panel_range.pack(fill=tk.X)

        inputs_row = tk.Frame(self.panel_range, bg="#0f172a")
        inputs_row.pack(fill=tk.X, pady=(0, 10))
        inputs_row.columnconfigure(0, weight=1)
        inputs_row.columnconfigure(1, weight=1)

        f_start = tk.Frame(inputs_row, bg="#0f172a")
        f_start.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        tk.Label(f_start, text="De:", font=("Segoe UI", 9, "bold"), bg="#0f172a", fg="#94a3b8").pack(anchor="w")
        self.entry_start = tk.Entry(
            f_start, font=("Segoe UI", 12, "bold"), bg="#020617", fg="#f1f5f9",
            insertbackground="white", relief=tk.FLAT, highlightthickness=1, highlightbackground="#334155"
        )
        self.entry_start.insert(0, "1")
        self.entry_start.pack(fill=tk.X, ipady=5, pady=(2, 0))

        f_end = tk.Frame(inputs_row, bg="#0f172a")
        f_end.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        tk.Label(f_end, text="Até:", font=("Segoe UI", 9, "bold"), bg="#0f172a", fg="#94a3b8").pack(anchor="w")
        self.entry_end = tk.Entry(
            f_end, font=("Segoe UI", 12, "bold"), bg="#020617", fg="#f1f5f9",
            insertbackground="white", relief=tk.FLAT, highlightthickness=1, highlightbackground="#334155"
        )
        self.entry_end.insert(0, "20")
        self.entry_end.pack(fill=tk.X, ipady=5, pady=(2, 0))

        self.btn_apply_range = tk.Button(
            self.panel_range, text="Gerar Números na Roleta", font=("Segoe UI", 10, "bold"),
            bg="#2563eb", fg="white", activebackground="#3b82f6", activeforeground="white",
            relief=tk.FLAT, pady=8, cursor="hand2", command=self.generate_from_range
        )
        self.btn_apply_range.pack(fill=tk.X)

        self.panel_list = tk.Frame(self.input_container, bg="#0f172a")
        self.txt_custom_list = tk.Text(
            self.panel_list, height=4, font=("Segoe UI", 10), bg="#020617", fg="#f1f5f9",
            insertbackground="white", relief=tk.FLAT, highlightthickness=1, highlightbackground="#334155",
            padx=8, pady=8
        )
        self.txt_custom_list.pack(fill=tk.X, pady=(0, 10))

        self.btn_apply_list = tk.Button(
            self.panel_list, text="Atualizar Roleta com Lista", font=("Segoe UI", 10, "bold"),
            bg="#2563eb", fg="white", activebackground="#3b82f6", activeforeground="white",
            relief=tk.FLAT, pady=8, cursor="hand2", command=self.generate_from_list
        )
        self.btn_apply_list.pack(fill=tk.X)

        tk.Frame(left_card, bg="#1e293b", height=1).pack(fill=tk.X, pady=14)

        dur_header = tk.Frame(left_card, bg="#0f172a")
        dur_header.pack(fill=tk.X, pady=(0, 6))

        tk.Label(
            dur_header, text="2. Duração do Giro",
            font=("Segoe UI", 11, "bold"), bg="#0f172a", fg="#e2e8f0"
        ).pack(side=tk.LEFT)

        self.duration_lbl = tk.Label(
            dur_header, text="5 segundos", font=("Segoe UI", 9, "bold"),
            bg="#1e293b", fg="#e2e8f0", padx=8, pady=2
        )
        self.duration_lbl.pack(side=tk.RIGHT)

        self.duration_var = tk.IntVar(value=5)
        self.scale_duration = ttk.Scale(
            left_card, from_=2, to=15, orient=tk.HORIZONTAL,
            variable=self.duration_var, command=self.on_duration_change
        )
        self.scale_duration.pack(fill=tk.X)

        dur_labels = tk.Frame(left_card, bg="#0f172a")
        dur_labels.pack(fill=tk.X, pady=(2, 0))
        tk.Label(dur_labels, text="2s (Rápido)", font=("Segoe UI", 8), bg="#0f172a", fg="#94a3b8").pack(side=tk.LEFT)
        tk.Label(dur_labels, text="8s", font=("Segoe UI", 8), bg="#0f172a", fg="#94a3b8").pack(side=tk.LEFT, expand=True)
        tk.Label(dur_labels, text="15s (Longo)", font=("Segoe UI", 8), bg="#0f172a", fg="#94a3b8").pack(side=tk.RIGHT)

        tk.Frame(left_card, bg="#1e293b", height=1).pack(fill=tk.X, pady=14)

        hist_header = tk.Frame(left_card, bg="#0f172a")
        hist_header.pack(fill=tk.X, pady=(0, 6))

        self.hist_title_lbl = tk.Label(
            hist_header, text="Histórico de Sorteados (0)",
            font=("Segoe UI", 10, "bold"), bg="#0f172a", fg="#e2e8f0"
        )
        self.hist_title_lbl.pack(side=tk.LEFT)

        self.btn_restore = tk.Button(
            hist_header, text="Restaurar Removidos", font=("Segoe UI", 9, "bold"),
            bg="#0f172a", fg="#60a5fa", activebackground="#0f172a", activeforeground="#93c5fd",
            disabledforeground="#475569", relief=tk.FLAT, cursor="hand2",
            state=tk.DISABLED, command=self.restore_all_items
        )
        self.btn_restore.pack(side=tk.RIGHT)

        self.history_box = tk.Text(
            left_card, height=5, font=("Segoe UI", 9, "bold"), bg="#020617", fg="#94a3b8",
            relief=tk.FLAT, highlightthickness=1, highlightbackground="#1e293b",
            padx=8, pady=8, state=tk.DISABLED, wrap=tk.WORD
        )
        self.history_box.tag_configure("removed", foreground="#fca5a5", overstrike=True)
        self.history_box.tag_configure("kept", foreground="#e2e8f0")
        self.history_box.tag_configure("empty", foreground="#64748b", font=("Segoe UI", 9, "italic"))
        self.history_box.pack(fill=tk.BOTH, expand=True)

        # ---------------- COLUNA DIREITA ----------------
        right_card = tk.Frame(main_frame, bg="#0f172a", padx=20, pady=20, highlightthickness=1, highlightbackground="#1e293b")
        right_card.grid(row=0, column=1, sticky="nsew", padx=(12, 0))

        self.canvas = tk.Canvas(right_card, bg="#0f172a", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda e: self.draw_wheel())

        self.status_lbl = tk.Label(
            right_card, text="", font=("Segoe UI", 9, "bold"),
            bg="#451a03", fg="#fcd34d", pady=6, padx=10
        )

        self.btn_spin = tk.Button(
            right_card, text="GIRAR ROLETA", font=("Segoe UI", 15, "bold"),
            bg="#059669", fg="white", activebackground="#10b981", activeforeground="white",
            disabledforeground="#64748b", relief=tk.FLAT, pady=12, cursor="hand2",
            command=self.start_spin
        )
        self.btn_spin.pack(fill=tk.X, pady=(12, 0))

    # --- Guarda de Integridade e Proteção de Propriedade ---
    def _verify_integrity(self):
        try:
            current_txt = self.footer_prefix_lbl.cget("text")
            current_url = self.footer_link_lbl.cget("text")
            current_digest = hashlib.sha256(
                (current_txt + current_url).encode("utf-8")
            ).hexdigest()

            footer_visible = self.footer.winfo_ismapped() and self.footer_link_lbl.winfo_ismapped()
            official_digest = "e69205d76b3fbff94e7634b2bb873943c32e6be732445bd82c7d1dc2b54d8a14"

            if (
                current_digest != official_digest
                or self._expected_digest != official_digest
                or not footer_visible
            ):
                self._trigger_ownership_lock()
                return False
            return True
        except Exception:
            self._trigger_ownership_lock()
            return False

    def _trigger_ownership_lock(self):
        if self._tampered:
            return
        self._tampered = True
        self.is_spinning = False
        self.btn_spin.configure(state=tk.DISABLED, text="BLOQUEADO - PROPRIEDADE PROTEGIDA", bg="#7f1d1d", disabledforeground="#fca5a5")
        self.btn_apply_range.configure(state=tk.DISABLED)
        self.btn_apply_list.configure(state=tk.DISABLED)
        self.show_status("AVISO DE PROPRIEDADE: Créditos originais de R.S.R alterados ou removidos.")
        messagebox.showwarning(
            "Aviso de Propriedade Intelectual",
            "A marca ou mensagem de utilização original de R.S.R foi alterada ou removida.\n\n"
            "Repositório oficial: https://github.com/profgeografo1\n\n"
            "Restaure o rodapé original para desbloquear a aplicação."
        )

    def _start_integrity_watchdog(self):
        self._verify_integrity()
        if not self._tampered:
            self.root.after(2000, self._start_integrity_watchdog)

    # --- Controle de Abas e Mensagens ---
    def switch_tab(self, mode):
        if self.is_spinning or self._tampered:
            return
        if mode == "range":
            self.btn_tab_range.configure(bg="#2563eb", fg="white")
            self.btn_tab_list.configure(bg="#020617", fg="#94a3b8")
            self.panel_list.pack_forget()
            self.panel_range.pack(fill=tk.X)
        else:
            self.btn_tab_list.configure(bg="#2563eb", fg="white")
            self.btn_tab_range.configure(bg="#020617", fg="#94a3b8")
            self.panel_range.pack_forget()
            self.panel_list.pack(fill=tk.X)

    def show_status(self, msg):
        if not msg:
            self.status_lbl.pack_forget()
        else:
            self.status_lbl.configure(text=msg)
            self.status_lbl.pack(fill=tk.X, before=self.btn_spin, pady=(6, 0))

    def on_duration_change(self, val):
        sec = int(float(val))
        self.spin_duration_sec = sec
        self.duration_lbl.configure(text=f"{sec} segundo{'s' if sec > 1 else ''}")

    # --- Lógica de Dados ---
    def generate_from_range(self):
        if self.is_spinning or not self._verify_integrity():
            return
        try:
            start = int(self.entry_start.get())
            end = int(self.entry_end.get())
        except ValueError:
            self.show_status("Por favor, insira números válidos.")
            return

        if start > end:
            start, end = end, start
            self.entry_start.delete(0, tk.END)
            self.entry_start.insert(0, str(start))
            self.entry_end.delete(0, tk.END)
            self.entry_end.insert(0, str(end))

        total = end - start + 1
        if total > 500:
            self.show_status("Limite máximo de 500 itens para manter a fluidez.")
            end = start + 499
            self.entry_end.delete(0, tk.END)
            self.entry_end.insert(0, str(end))
        else:
            self.show_status("")

        items = [str(i) for i in range(start, end + 1)]
        self.set_wheel_items(items)

    def generate_from_list(self):
        if self.is_spinning or not self._verify_integrity():
            return
        raw_text = self.txt_custom_list.get("1.0", tk.END).strip()
        if not raw_text:
            self.show_status("Digite pelo menos 1 item na lista.")
            return

        items = [item.strip() for item in re.split(r"[\n,]+", raw_text) if item.strip()]
        if not items:
            self.show_status("Nenhum item válido encontrado.")
            return

        if len(items) > 500:
            self.show_status("Apenas os primeiros 500 itens foram carregados.")
            items = items[:500]
        else:
            self.show_status("")

        self.set_wheel_items(items)

    def set_wheel_items(self, items):
        self.all_initial_items = list(items)
        self.active_items = list(items)
        self.history_items = []
        self.current_angle = 0.0
        self.update_ui_state()
        self.draw_wheel()

    def restore_all_items(self):
        if self.is_spinning or not self.all_initial_items or not self._verify_integrity():
            return
        self.active_items = list(self.all_initial_items)
        self.history_items = []
        self.show_status("Todos os itens foram restaurados na roleta.")
        self.update_ui_state()
        self.draw_wheel()

    def update_ui_state(self):
        if self._tampered:
            return
        self.active_count_lbl.configure(text=str(len(self.active_items)))
        self.hist_title_lbl.configure(text=f"Histórico de Sorteados ({len(self.history_items)})")

        can_restore = not (len(self.active_items) == len(self.all_initial_items) and len(self.history_items) == 0)
        self.btn_restore.configure(state=tk.NORMAL if (can_restore and not self.is_spinning) else tk.DISABLED)

        if len(self.active_items) == 0:
            self.btn_spin.configure(state=tk.DISABLED, text="ROLETA VAZIA", bg="#1e293b")
        else:
            self.btn_spin.configure(
                state=tk.DISABLED if self.is_spinning else tk.NORMAL,
                text="GIRANDO..." if self.is_spinning else "GIRAR ROLETA",
                bg="#1e293b" if self.is_spinning else "#059669"
            )

        self.history_box.configure(state=tk.NORMAL)
        self.history_box.delete("1.0", tk.END)
        if not self.history_items:
            self.history_box.insert(tk.END, "Nenhum item sorteado ainda.", "empty")
        else:
            for idx, entry in enumerate(self.history_items):
                tag = "removed" if entry["removed"] else "kept"
                if idx > 0:
                    self.history_box.insert(tk.END, "  |  ", "kept")
                self.history_box.insert(tk.END, f"{idx + 1}º: {entry['value']}", tag)
        self.history_box.configure(state=tk.DISABLED)

    def set_controls_disabled(self, disabled):
        state = tk.DISABLED if disabled else tk.NORMAL
        self.btn_apply_range.configure(state=state)
        self.btn_apply_list.configure(state=state)
        self.scale_duration.configure(state=state)
        self.update_ui_state()

    # --- Renderização da Roleta ---
    def draw_wheel(self):
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w <= 10 or h <= 10:
            return

        size = min(w, h)
        cx = w / 2
        cy = (h / 2) + 8
        radius = (size / 2) - 24
        if radius <= 10:
            return

        count = len(self.active_items)

        if count == 0:
            self.canvas.create_oval(
                cx - radius, cy - radius, cx + radius, cy + radius,
                fill="#1e293b", outline="#334155", width=4
            )
            self.canvas.create_text(
                cx, cy, text="Sem itens na roleta",
                fill="#94a3b8", font=("Segoe UI", 14, "bold")
            )
            self.draw_pointer(cx, cy - radius)
            return

        slice_deg = 360.0 / count
        slice_rad = (math.pi * 2) / count

        if count > 80:
            font_size = 7
        elif count > 40:
            font_size = 9
        elif count > 20:
            font_size = 11
        elif count > 10:
            font_size = 13
        else:
            font_size = 15

        outline_color = "#0f172a" if count <= 120 else ""

        for i in range(count):
            start_rad = self.current_angle + (i * slice_rad)
            start_deg = -math.degrees(start_rad)
            extent_deg = -slice_deg

            color_idx = i % len(self.SLICE_COLORS)
            if i == count - 1 and count > 1 and color_idx == 0:
                color_idx = 1

            if count == 1:
                self.canvas.create_oval(
                    cx - radius, cy - radius, cx + radius, cy + radius,
                    fill=self.SLICE_COLORS[0], outline="#0f172a", width=2
                )
            else:
                self.canvas.create_arc(
                    cx - radius, cy - radius, cx + radius, cy + radius,
                    start=start_deg, extent=extent_deg,
                    fill=self.SLICE_COLORS[color_idx],
                    outline=outline_color, width=1.5 if count <= 120 else 0
                )

            if count <= 150:
                mid_rad = start_rad + (slice_rad / 2.0)
                text_dist = radius * 0.68
                tx = cx + math.cos(mid_rad) * text_dist
                ty = cy + math.sin(mid_rad) * text_dist
                text_angle = -math.degrees(mid_rad) % 360

                label = self.active_items[i]
                if len(label) > 16:
                    label = label[:14] + ".."

                self.canvas.create_text(
                    tx, ty, text=label, fill="#f8fafc",
                    font=("Segoe UI", font_size, "bold"),
                    angle=text_angle
                )

        self.canvas.create_oval(
            cx - radius, cy - radius, cx + radius, cy + radius,
            outline="#334155", width=5
        )

        hub_r = max(14, radius * 0.11)
        self.canvas.create_oval(
            cx - hub_r, cy - hub_r, cx + hub_r, cy + hub_r,
            fill="#020617", outline="#475569", width=3
        )

        self.draw_pointer(cx, cy - radius)

    def draw_pointer(self, cx, top_y):
        points = [
            cx, top_y + 18,
            cx - 15, top_y - 16,
            cx + 15, top_y - 16
        ]
        self.canvas.create_polygon(points, fill="#ef4444", outline="#020617", width=2)

    # --- Lógica do Giro ---
    def start_spin(self):
        if self.is_spinning or len(self.active_items) == 0 or not self._verify_integrity():
            return

        if len(self.active_items) == 1:
            self.current_winner_index = 0
            self.open_result_modal(self.active_items[0])
            return

        self.is_spinning = True
        self.show_status("")
        self.set_controls_disabled(True)

        self.spin_start_time = time.perf_counter()
        self.start_angle = self.current_angle % (math.pi * 2)

        extra_spins = max(4, round(self.spin_duration_sec * 1.8))
        random_offset = random.random() * (math.pi * 2)

        self.target_angle = self.start_angle + (extra_spins * math.pi * 2) + random_offset
        self.animate_spin()

    def ease_out_quart(self, t):
        return 1.0 - math.pow(1.0 - t, 4)

    def animate_spin(self):
        elapsed = time.perf_counter() - self.spin_start_time
        progress = min(elapsed / self.spin_duration_sec, 1.0)
        eased_progress = self.ease_out_quart(progress)

        self.current_angle = self.start_angle + (self.target_angle - self.start_angle) * eased_progress
        self.draw_wheel()

        if progress < 1.0:
            self.root.after(16, self.animate_spin)
        else:
            self.finish_spin()

    def finish_spin(self):
        self.is_spinning = False
        self.set_controls_disabled(False)
        self.current_angle = self.current_angle % (math.pi * 2)

        count = len(self.active_items)
        slice_angle = (math.pi * 2) / count
        pointer_angle = math.pi * 1.5

        relative_angle = (pointer_angle - self.current_angle) % (math.pi * 2)
        if relative_angle < 0:
            relative_angle += math.pi * 2

        self.current_winner_index = int(relative_angle // slice_angle) % count
        winner_value = self.active_items[self.current_winner_index]

        self.update_ui_state()
        self.open_result_modal(winner_value)

    # --- Modal de Resultado ---
    def open_result_modal(self, winner_text):
        modal = tk.Toplevel(self.root)
        modal.title("Resultado Sorteado")
        modal.configure(bg="#0f172a")
        modal.resizable(False, False)
        modal.transient(self.root)
        modal.grab_set()

        w, h = 420, 310
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (w // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (h // 2)
        modal.geometry(f"{w}x{h}+{x}+{y}")

        container = tk.Frame(modal, bg="#0f172a", padx=24, pady=24, highlightthickness=2, highlightbackground="#334155")
        container.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            container, text="RESULTADO SORTEADO", font=("Segoe UI", 8, "bold"),
            bg="#451a03", fg="#fcd34d", padx=10, pady=4
        ).pack()

        winner_box = tk.Frame(container, bg="#020617", pady=18, padx=12, highlightthickness=1, highlightbackground="#1e293b")
        winner_box.pack(fill=tk.X, pady=16)

        tk.Label(
            winner_box, text=winner_text, font=("Segoe UI", 26, "bold"),
            bg="#020617", fg="#ffffff", wraplength=340
        ).pack()

        btn_remove = tk.Button(
            container, text="Remover da próxima rodada", font=("Segoe UI", 11, "bold"),
            bg="#dc2626", fg="white", activebackground="#ef4444", activeforeground="white",
            relief=tk.FLAT, pady=10, cursor="hand2",
            command=lambda: self.handle_remove_winner(modal)
        )
        btn_remove.pack(fill=tk.X, pady=(0, 8))
        btn_remove.focus_set()

        btn_keep = tk.Button(
            container, text="Manter na roleta e fechar", font=("Segoe UI", 9, "bold"),
            bg="#1e293b", fg="#e2e8f0", activebackground="#334155", activeforeground="white",
            relief=tk.FLAT, pady=8, cursor="hand2",
            command=lambda: self.handle_keep_winner(modal)
        )
        btn_keep.pack(fill=tk.X)

        modal.protocol("WM_DELETE_WINDOW", lambda: self.handle_keep_winner(modal))

    def handle_remove_winner(self, modal):
        if 0 <= self.current_winner_index < len(self.active_items):
            removed_val = self.active_items.pop(self.current_winner_index)
            self.history_items.append({"value": removed_val, "removed": True})
        self.current_winner_index = -1
        modal.destroy()
        self.update_ui_state()
        self.draw_wheel()

    def handle_keep_winner(self, modal):
        if 0 <= self.current_winner_index < len(self.active_items):
            kept_val = self.active_items[self.current_winner_index]
            self.history_items.append({"value": kept_val, "removed": False})
        self.current_winner_index = -1
        modal.destroy()
        self.update_ui_state()


if __name__ == "__main__":
    root = tk.Tk()
    app = RoletaSorteioApp(root)
    root.mainloop()
