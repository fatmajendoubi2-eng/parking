"""Interface graphique Tkinter du système de gestion de parking."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import cv2
from PIL import Image, ImageTk

import database as db
import detection
import ocr

LARG_APERCU, HAUT_APERCU = 480, 340


class ParkingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestion de Parking - Reconnaissance de plaques")
        self.root.geometry("1050x650")
        self.photo = None
        self._construire()
        self.actualiser()

    # ---------- construction de l'interface ----------
    def _construire(self):
        haut = tk.Frame(self.root)
        haut.pack(fill="x", padx=10, pady=8)
        self.lbl_places = tk.Label(haut, font=("Arial", 14, "bold"))
        self.lbl_places.pack(side="left")

        corps = tk.Frame(self.root)
        corps.pack(fill="both", expand=True, padx=10)

        # --- colonne gauche : image + contrôles ---
        gauche = tk.Frame(corps)
        gauche.pack(side="left", fill="y")
        self.canvas = tk.Label(gauche, bg="#222", width=LARG_APERCU // 8,
                               height=HAUT_APERCU // 17, text="Aucune image",
                               fg="white")
        self.canvas.pack(pady=5)

        btns = tk.Frame(gauche)
        btns.pack(pady=5)
        tk.Button(btns, text="Charger une image", command=self.charger_image
                  ).grid(row=0, column=0, padx=4)
        tk.Button(btns, text="Capturer (caméra)", command=self.capturer
                  ).grid(row=0, column=1, padx=4)

        tk.Label(gauche, text="Plaque détectée (modifiable) :").pack(pady=(12, 2))
        self.var_plaque = tk.StringVar()
        tk.Entry(gauche, textvariable=self.var_plaque, font=("Arial", 16),
                 justify="center", width=18).pack()

        actions = tk.Frame(gauche)
        actions.pack(pady=12)
        tk.Button(actions, text="Enregistrer ENTRÉE", bg="#4caf50", fg="white",
                  width=18, command=self.entree).grid(row=0, column=0, padx=4)
        tk.Button(actions, text="Enregistrer SORTIE", bg="#e53935", fg="white",
                  width=18, command=self.sortie).grid(row=0, column=1, padx=4)

        self.lbl_msg = tk.Label(gauche, text="", wraplength=440, fg="#333")
        self.lbl_msg.pack(pady=5)

        # --- colonne droite : historique ---
        droite = tk.Frame(corps)
        droite.pack(side="right", fill="both", expand=True, padx=(15, 0))
        tk.Label(droite, text="Historique", font=("Arial", 12, "bold")).pack(anchor="w")
        cols = ("id", "plaque", "entree", "sortie", "duree", "statut")
        self.tableau = ttk.Treeview(droite, columns=cols, show="headings")
        largeurs = (40, 100, 135, 135, 70, 70)
        for c, l in zip(cols, largeurs):
            self.tableau.heading(c, text=c.capitalize())
            self.tableau.column(c, width=l, anchor="center")
        scroll = ttk.Scrollbar(droite, orient="vertical", command=self.tableau.yview)
        self.tableau.configure(yscrollcommand=scroll.set)
        self.tableau.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    # ---------- acquisition de l'image ----------
    def charger_image(self):
        chemin = filedialog.askopenfilename(
            filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp")])
        if not chemin:
            return
        img = cv2.imread(chemin)
        if img is None:
            messagebox.showerror("Erreur", "Impossible de lire cette image.")
            return
        self.analyser(img)

    def capturer(self):
        cap = cv2.VideoCapture(0)
        ok, img = cap.read()
        cap.release()
        if not ok:
            messagebox.showerror("Erreur", "Caméra introuvable.")
            return
        self.analyser(img)

    # ---------- détection + OCR ----------
    def analyser(self, img):
        plaque_img, bbox = detection.detecter_plaque(img)
        affichage = img.copy()
        if plaque_img is None:
            self.var_plaque.set("")
            self.message("Plaque non détectée : saisissez-la manuellement.")
        else:
            x, y, w, h = bbox
            cv2.rectangle(affichage, (x, y), (x + w, y + h), (0, 255, 0), 3)
            try:
                texte = ocr.lire_plaque(plaque_img)
            except Exception as e:  # Tesseract absent, etc.
                texte = ""
                messagebox.showerror("OCR", f"Erreur Tesseract :\n{e}")
            self.var_plaque.set(texte)
            self.message("Plaque lue : vérifiez le texte avant d'enregistrer.")
        self.afficher(affichage)

    def afficher(self, img_bgr):
        h, w = img_bgr.shape[:2]
        k = min(LARG_APERCU / w, HAUT_APERCU / h)
        img = cv2.resize(img_bgr, (int(w * k), int(h * k)))
        img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        self.photo = ImageTk.PhotoImage(img)
        self.canvas.configure(image=self.photo, text="", width=img.width,
                              height=img.height)

    # ---------- actions parking ----------
    def _plaque(self):
        p = " ".join(self.var_plaque.get().upper().split())
        if not p:
            messagebox.showwarning("Attention", "Plaque vide.")
        return p

    def entree(self):
        p = self._plaque()
        if not p:
            return
        if db.places_occupees() >= db.CAPACITE:
            messagebox.showwarning("Parking complet",
                                   "Aucune place libre : entrée refusée.")
            return
        ok, msg = db.enregistrer_entree(p)
        self.message(msg, ok)
        self.actualiser()

    def sortie(self):
        p = self._plaque()
        if not p:
            return
        ok, msg = db.enregistrer_sortie(p)
        self.message(msg, ok)
        self.actualiser()

    # ---------- affichage ----------
    def message(self, texte, ok=True):
        self.lbl_msg.config(text=texte, fg="#2e7d32" if ok else "#c62828")

    def actualiser(self):
        occ = db.places_occupees()
        libres = db.CAPACITE - occ
        self.lbl_places.config(
            text=f"Places : {occ}/{db.CAPACITE} occupées  |  {libres} libres",
            fg="#c62828" if libres == 0 else "#2e7d32")
        self.tableau.delete(*self.tableau.get_children())
        for row in db.historique():
            self.tableau.insert("", "end", values=[v if v else "" for v in row])

    def fermer(self):
        self.root.destroy()
