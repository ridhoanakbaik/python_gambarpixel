import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import numpy as np
import pandas as pd
import os

class ImagePixelReaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Pembaca Pixel & Matrix Gambar")

        self.image = None
        self.img_path = None
        self.tk_img = None

        # Tombol pilih gambar
        self.btn_open = tk.Button(root, text="Pilih Gambar", command=self.open_image)
        self.btn_open.pack(pady=5)

        # Canvas untuk menampilkan gambar
        self.canvas = tk.Label(root)
        self.canvas.pack()

        # Input koordinat pixel
        frame_xy = tk.Frame(root)
        frame_xy.pack(pady=5)
        tk.Label(frame_xy, text="X:").grid(row=0, column=0)
        self.entry_x = tk.Entry(frame_xy, width=5)
        self.entry_x.grid(row=0, column=1, padx=5)
        tk.Label(frame_xy, text="Y:").grid(row=0, column=2)
        self.entry_y = tk.Entry(frame_xy, width=5)
        self.entry_y.grid(row=0, column=3, padx=5)

        self.btn_pixel = tk.Button(frame_xy, text="Baca Pixel", command=self.read_pixel)
        self.btn_pixel.grid(row=0, column=4, padx=10)

        # Hasil pixel
        self.lbl_pixel = tk.Label(root, text="Pixel RGB: -")
        self.lbl_pixel.pack(pady=5)

        # Tombol manual simpan matrix grayscale
        self.btn_save_gray = tk.Button(root, text="Simpan Matrix Grayscale ke CSV", command=self.save_matrix_gray)
        self.btn_save_gray.pack(pady=5)

        # Tombol manual simpan matrix warna
        self.btn_save_color = tk.Button(root, text="Simpan Matrix Warna ke CSV", command=self.save_matrix_color)
        self.btn_save_color.pack(pady=5)

    def open_image(self):
        filetypes = [("Image files", "*.png;*.jpg;*.jpeg;*.bmp"), ("All files", "*.*")]
        path = filedialog.askopenfilename(filetypes=filetypes)
        if not path:
            return
        self.img_path = path
        self.image = Image.open(path)

        # Resize agar muat di GUI
        img_resized = self.image.copy()
        img_resized.thumbnail((300, 300))
        self.tk_img = ImageTk.PhotoImage(img_resized)
        self.canvas.config(image=self.tk_img)
        self.lbl_pixel.config(text="Pixel RGB: -")

        # Auto export CSV
        self.auto_export_csv()

    def read_pixel(self):
        if self.image is None:
            messagebox.showwarning("Peringatan", "Pilih gambar dulu!")
            return
        try:
            x = int(self.entry_x.get())
            y = int(self.entry_y.get())
            px = self.image.load()
            val = px[x, y]
            self.lbl_pixel.config(text=f"Pixel RGB: {val}")
        except Exception as e:
            messagebox.showerror("Error", f"Gagal membaca pixel: {e}")

    def save_matrix_gray(self, save_path=None):
        img_gray = self.image.convert("L")
        arr = np.array(img_gray)
        if not save_path:
            save_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if save_path:
            pd.DataFrame(arr).to_csv(save_path, index=False, header=False)
            messagebox.showinfo("Berhasil", f"Matrix Grayscale disimpan ke {save_path}")

    def save_matrix_color(self, save_path=None):
        img_rgb = self.image.convert("RGB")
        arr = np.array(img_rgb)
        h, w, c = arr.shape
        rows = []
        for y in range(h):
            row_vals = []
            for x in range(w):
                row_vals.extend(arr[y, x].tolist())  # R,G,B
            rows.append(row_vals)
        cols = []
        for i in range(w):
            cols.extend([f"R_{i}", f"G_{i}", f"B_{i}"])
        df = pd.DataFrame(rows, columns=cols)
        if not save_path:
            save_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if save_path:
            df.to_csv(save_path, index=False)
            messagebox.showinfo("Berhasil", f"Matrix Warna disimpan ke {save_path}")

    def auto_export_csv(self):
        """Otomatis simpan CSV grayscale dan warna di folder gambar"""
        if not self.img_path or self.image is None:
            return
        base, _ = os.path.splitext(self.img_path)
        gray_path = base + "_gray.csv"
        color_path = base + "_color.csv"
        try:
            self.save_matrix_gray(save_path=gray_path)
            self.save_matrix_color(save_path=color_path)
            messagebox.showinfo("Auto Export", f"Matrix otomatis disimpan:\n{gray_path}\n{color_path}")
        except Exception as e:
            messagebox.showerror("Error Auto Export", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = ImagePixelReaderApp(root)
    root.mainloop()
