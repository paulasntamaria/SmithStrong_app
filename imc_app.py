import tkinter as tk
from tkinter import ttk, messagebox
from logic_imc import (
    load_data, save_data,
    calcular_imc, categoria_imc,
    sugerencia_dieta, sugerencia_rutina,
    registrar_historial
)


class IMCApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SmithStrong - Calculadora IMC")
        self.geometry("900x600")
        self.resizable(False, False)
        self.current_user = None
        self.data = load_data()   # ✅ ahora data es atributo

        # 🎨 --- Estilos personalizados ---
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("TFrame", background="#f4f6f9")
        style.configure("TLabel", background="#f4f6f9", font=("Segoe UI", 11))
        style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"), foreground="#2c3e50", background="#f4f6f9")
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=6)
        style.map("TButton", background=[("active", "#2980b9")], foreground=[("active", "white")])

        self.create_widgets()

    def create_widgets(self):
        self.container = ttk.Frame(self, padding=15)
        self.container.pack(fill="both", expand=True)

        self.frames = {}
        for F in (LoginFrame, RegisterFrame, MainFrame, HistorialFrame):
            frame = F(self.container, self)
            self.frames[F.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("LoginFrame")

    def show_frame(self, name):
        self.frames[name].tkraise()

    def login(self, username):
        self.current_user = username
        self.data = load_data()  # ✅ recargar datos desde archivo
        users = self.data.setdefault("users", {})
        users.setdefault(username, {"profile": {}, "history": []})
        save_data(self.data)
        self.frames["MainFrame"].refresh_user()
        self.show_frame("MainFrame")

    def logout(self):
        self.current_user = None
        self.data = load_data()  # ✅ recargar datos al cerrar sesión
        self.show_frame("LoginFrame")


# --- Frames ---
class LoginFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        ttk.Label(self, text="💪 SmithStrong", style="Header.TLabel").pack(pady=10)
        ttk.Label(self, text="Inicia sesión para continuar", font=("Segoe UI", 12)).pack(pady=5)

        frm = ttk.Frame(self, padding=15, relief="ridge", borderwidth=2)
        frm.pack(pady=20)

        ttk.Label(frm, text="Usuario:").grid(row=0, column=0, sticky="e", pady=5, padx=5)
        self.ent_user = ttk.Entry(frm, width=25); self.ent_user.grid(row=0, column=1, pady=5)

        ttk.Label(frm, text="Contraseña:").grid(row=1, column=0, sticky="e", pady=5, padx=5)
        self.ent_pass = ttk.Entry(frm, show="*", width=25); self.ent_pass.grid(row=1, column=1, pady=5)

        ttk.Button(self, text="Entrar", command=self.handle_login).pack(pady=10)
        ttk.Button(self, text="Registrar nuevo usuario",
                   command=lambda: controller.show_frame("RegisterFrame")).pack()

    def handle_login(self):
        u, p = self.ent_user.get().strip(), self.ent_pass.get().strip()
        if not u or not p:
            messagebox.showwarning("Datos incompletos", "Ingrese usuario y contraseña."); return
        if u in self.controller.data.get("users", {}) and self.controller.data["users"][u]["profile"].get("password") == p:
            self.controller.login(u)
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos.")


class RegisterFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        ttk.Label(self, text="📝 Registrar usuario", style="Header.TLabel").pack(pady=10)

        frm = ttk.Frame(self, padding=15, relief="ridge", borderwidth=2)
        frm.pack(pady=20)
        labels = ["Usuario", "Contraseña", "Nombre", "Edad", "Género (M/F)"]
        self.entries = {}
        for i, lab in enumerate(labels):
            ttk.Label(frm, text=lab+":").grid(row=i, column=0, padx=5, pady=4, sticky="e")
            ent = ttk.Entry(frm, width=25); ent.grid(row=i, column=1, pady=4)
            self.entries[lab] = ent

        ttk.Button(self, text="Crear cuenta", command=self.create_account).pack(pady=10)
        ttk.Button(self, text="Volver", command=lambda: controller.show_frame("LoginFrame")).pack()

    def create_account(self):
        user = self.entries["Usuario"].get().strip()
        pwd = self.entries["Contraseña"].get().strip()
        name = self.entries["Nombre"].get().strip()
        edad = self.entries["Edad"].get().strip()
        genero = self.entries["Género (M/F)"].get().strip()
        if not all([user, pwd, name, edad, genero]):
            messagebox.showwarning("Faltan datos", "Complete todos los campos."); return
        if user in self.controller.data.get("users", {}):
            messagebox.showerror("Existe", "El usuario ya existe."); return
        self.controller.data.setdefault("users", {})[user] = {
            "profile": {"password": pwd, "name": name, "edad": edad, "genero": genero},
            "history": []
        }
        save_data(self.controller.data)
        messagebox.showinfo("Listo", f"Usuario '{user}' creado.")
        self.controller.show_frame("LoginFrame")


class MainFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent); self.controller = controller

        topbar = ttk.Frame(self); topbar.pack(fill="x", pady=5)
        self.lbl_user = ttk.Label(topbar, text="Usuario: -", font=("Segoe UI", 12, "bold"))
        self.lbl_user.pack(side="left", padx=6)

        ttk.Button(topbar, text=" Ver historial", command=lambda: controller.show_frame("HistorialFrame")).pack(side="right", padx=5)
        ttk.Button(topbar, text="Cerrar sesión", command=controller.logout).pack(side="right", padx=5)

        # Formulario
        form = ttk.LabelFrame(self, text=" Calcular IMC", padding=10)
        form.pack(fill="x", padx=8, pady=8)
        frm = ttk.Frame(form); frm.pack(padx=6, pady=6)

        self.ent_peso, self.ent_altura, self.ent_edad, self.ent_genero, self.ent_cond = \
            (ttk.Entry(frm, width=25), ttk.Entry(frm, width=25), ttk.Entry(frm, width=25), ttk.Entry(frm, width=25), ttk.Entry(frm, width=40))

        labels = ["Peso (kg):", "Altura (m):", "Edad:", "Género (M/F):", "Condiciones (coma):"]
        entries = [self.ent_peso, self.ent_altura, self.ent_edad, self.ent_genero, self.ent_cond]
        for i, (lab, ent) in enumerate(zip(labels, entries)):
            ttk.Label(frm, text=lab).grid(row=i, column=0, sticky="e", pady=4, padx=5)
            ent.grid(row=i, column=1, pady=4, sticky="w")

        ttk.Button(form, text="Calcular IMC", command=self.handle_calculo).pack(pady=10)

        self.txt_result = tk.Text(self, height=12, wrap="word", font=("Consolas", 11), bg="#ecf0f1")
        self.txt_result.pack(fill="both", expand=True, padx=8, pady=8)

    def refresh_user(self):
        self.lbl_user.config(text=f"Usuario: {self.controller.current_user}")

    def handle_calculo(self):
        u = self.controller.current_user
        try:
            peso, altura = float(self.ent_peso.get()), float(self.ent_altura.get())
            edad, genero = int(self.ent_edad.get()), self.ent_genero.get().strip()
            condiciones = [c.strip().lower() for c in self.ent_cond.get().split(",") if c.strip()]
        except Exception:
            messagebox.showerror("Error", "Revisa los datos numéricos."); return

        imc = calcular_imc(peso, altura)
        cat = categoria_imc(imc)
        dieta = sugerencia_dieta(cat, condiciones)
        rutina = sugerencia_rutina(edad, genero, cat, condiciones)
        entry = registrar_historial(self.controller.data, u, peso, altura, imc, cat, condiciones, dieta, rutina)

        out = (
            f"📅 Fecha: {entry['timestamp']}\n"
            f"⚖️ IMC: {entry['imc']} ({entry['categoria']})\n\n"
            f"🥗 Dieta: {entry['dieta']}\n\n"
            f"🏃 Rutina: {entry['rutina']}"
        )
        self.txt_result.delete("1.0", tk.END)
        self.txt_result.insert(tk.END, out)


class HistorialFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent); self.controller = controller

        ttk.Label(self, text="📜 Historial de IMC", style="Header.TLabel").pack(pady=10)
        self.txt_hist = tk.Text(self, height=20, wrap="word", font=("Consolas", 11), bg="#ecf0f1")
        self.txt_hist.pack(fill="both", expand=True, padx=8, pady=8)

        bottom = ttk.Frame(self); bottom.pack(fill="x", pady=5)
        ttk.Button(bottom, text="Volver", command=lambda: controller.show_frame("MainFrame")).pack(side="left", padx=5)
        ttk.Button(bottom, text="Cerrar sesión", command=controller.logout).pack(side="right", padx=5)

    def tkraise(self, *args, **kwargs):
        super().tkraise(*args, **kwargs)
        self.mostrar_historial()

    def mostrar_historial(self):
        u = self.controller.current_user
        historial = self.controller.data["users"].get(u, {}).get("history", [])
        self.txt_hist.delete("1.0", tk.END)
        if not historial:
            self.txt_hist.insert(tk.END, " No hay registros todavía.")
            return
        for h in historial:
            self.txt_hist.insert(tk.END,
                f"{h['timestamp']} - IMC: {h['imc']} ({h['categoria']})\n"
                f"Peso: {h['peso']} kg, Altura: {h['altura']} m\n"
                f"Condiciones: {', '.join(h['condiciones']) if h['condiciones'] else 'Ninguna'}\n"
                f" Dieta: {h['dieta']}\n Rutina: {h['rutina']}\n\n"
            )


if __name__ == "__main__":
    app = IMCApp()
    app.mainloop()
