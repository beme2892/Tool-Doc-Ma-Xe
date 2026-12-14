import os
import threading
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import easyocr
import pandas as pd
import cv2

class OCRApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Phần Mềm Đọc Mã Khung & Mã Máy (EasyOCR)")
        self.root.geometry("650x550")
        self.root.resizable(False, False)
        
        # Biến lưu trữ
        self.folder_path = tk.StringVar()
        self.prefix_frame = tk.StringVar(value="RL9Y3DHL7T2DT")
        self.prefix_machine = tk.StringVar(value="HFT48V600WA10")
        self.reader = None
        
        self.setup_ui()

    def setup_ui(self):
        # Frame thông tin
        frame_input = tk.LabelFrame(self.root, text=" Cấu hình đọc ảnh ", padx=10, pady=10)
        frame_input.pack(padx=15, pady=10, fill="x")

        # Chọn thư mục
        tk.Label(frame_input, text="Thư mục ảnh:").grid(row=0, column=0, sticky="w", pady=5)
        tk.Entry(frame_input, textvariable=self.folder_path, width=40, state="readonly").grid(row=0, column=1, padx=5, pady=5)
        tk.Button(frame_input, text="Chọn...", command=self.select_folder).grid(row=0, column=2, padx=5)

        # Tiền tố Mã Khung
        tk.Label(frame_input, text="Tiền tố Mã Khung:").grid(row=1, column=0, sticky="w", pady=5)
        tk.Entry(frame_input, textvariable=self.prefix_frame, width=25).grid(row=1, column=1, sticky="w", padx=5)

        # Tiền tố Mã Máy
        tk.Label(frame_input, text="Tiền tố Mã Máy:").grid(row=2, column=0, sticky="w", pady=5)
        tk.Entry(frame_input, textvariable=self.prefix_machine, width=25).grid(row=2, column=1, sticky="w", padx=5)

        # Nút bắt đầu
        self.btn_start = tk.Button(self.root, text="BẮT ĐẦU ĐỌC ẢNH", bg="#4CAF50", fg="white", font=("Arial", 12, "bold"), command=self.start_processing)
        self.btn_start.pack(pady=10, fill="x", padx=15)

        # Thanh tiến trình
        self.progress = ttk.Progressbar(self.root, orient="horizontal", length=600, mode="determinate")
        self.progress.pack(pady=5)

        # Log hiển thị
        frame_log = tk.LabelFrame(self.root, text=" Nhật ký xử lý ", padx=10, pady=10)
        frame_log.pack(padx=15, pady=5, fill="both", expand=True)
        
        self.log_text = tk.Text(frame_log, height=12, state="disabled", bg="#f0f0f0")
        self.log_text.pack(side="left", fill="both", expand=True)
        
        scrollbar = tk.Scrollbar(frame_log, command=self.log_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.log_text.config(yscrollcommand=scrollbar.set)

    def select_folder(self):
        folder = filedialog.askdirectory(title="Chọn thư mục chứa ảnh")
        if folder:
            self.folder_path.set(folder)

    def log(self, message):
        self.log_text.config(state="normal")
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")

    def clean_text(self, text):
        if not text: return ""
        return re.sub(r'[^A-Z0-9]', '', text.upper())

    def start_processing(self):
        folder = self.folder_path.get()
        if not folder or not os.path.exists(folder):
            messagebox.showerror("Lỗi", "Vui lòng chọn thư mục ảnh hợp lệ!")
            return
        
        self.btn_start.config(state="disabled", text="ĐANG XỬ LÝ...")
        self.progress['value'] = 0
        self.log_text.config(state="normal")
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state="disabled")
        
        # Chạy trong luồng riêng để không treo giao diện
        threading.Thread(target=self.process_images, args=(folder,), daemon=True).start()

    def process_images(self, folder):
        prefix_frame = self.prefix_frame.get().strip().upper()
        prefix_machine = self.prefix_machine.get().strip().upper()
        
        self.log("[INFO] Đang khởi tạo AI đọc chữ (EasyOCR)... (Lần đầu có thể mất 1-2 phút)")
        try:
            if self.reader is None:
                self.reader = easyocr.Reader(['en'], gpu=False)
        except Exception as e:
            self.log(f"[LỖI] Không thể khởi tạo AI: {e}")
            self.reset_button()
            return

        valid_extensions = ('.png', '.jpg', '.jpeg', '.bmp')
        images = [f for f in os.listdir(folder) if f.lower().endswith(valid_extensions)]
        
        if not images:
            self.log("[LỖI] Không tìm thấy ảnh nào trong thư mục!")
            self.reset_button()
            return

        self.log(f"[INFO] Tìm thấy {len(images)} ảnh. Bắt đầu xử lý...\n")
        
        self.progress['maximum'] = len(images)
        frames_list = []
        machines_list = []

        for idx, img_name in enumerate(images):
            img_path = os.path.join(folder, img_name)
            self.log(f"[{idx+1}/{len(images)}] Đang đọc: {img_name}")
            
            try:
                result = self.reader.readtext(img_path, detail=0)
                raw_text = " ".join(result)
                clean_txt = self.clean_text(raw_text)
                
                # Xử lý Mã Khung
                if prefix_frame in clean_txt:
                    match = re.search(f"{prefix_frame}[A-Z0-9]+", clean_txt)
                    if match:
                        frames_list.append(match.group(0))
                        self.log(f"   -> ✔ Mã Khung: {match.group(0)}")
                    else:
                        self.log("   -> ⚠ Có tiền tố Khung nhưng không đọc được đuôi.")
                
                # Xử lý Mã Máy
                elif prefix_machine in clean_txt:
                    match = re.search(f"{prefix_machine}[A-Z0-9]+", clean_txt)
                    if match:
                        machines_list.append(match.group(0))
                        self.log(f"   -> ✔ Mã Máy: {match.group(0)}")
                    else:
                        self.log("   -> ⚠ Có tiền tố Máy nhưng không đọc được đuôi.")
                else:
                    self.log("   -> ❌ Không nhận diện được tiền tố. Bỏ qua.")
                    
            except Exception as e:
                self.log(f"   -> ❌ Lỗi đọc ảnh: {e}")

            # Cập nhật tiến trình
            self.progress['value'] = idx + 1
            self.root.update_idletasks()

        # Xuất Excel
        self.log("\n[INFO] Đang xuất file Excel...")
        df_frames = pd.DataFrame(frames_list, columns=["Số Khung"])
        df_machines = pd.DataFrame(machines_list, columns=["Số Máy"])
        df_final = pd.concat([df_frames, df_machines], axis=1)
        
        output_file = os.path.join(folder, "KetQua_DocAnh.xlsx")
        try:
            df_final.to_excel(output_file, index=False)
            self.log(f"\n[THÀNH CÔNG] Đã lưu file tại:\n{output_file}")
            self.log(f"- Số Khung: {len(frames_list)} | Số Máy: {len(machines_list)}")
            messagebox.showinfo("Hoàn tất", f"Đã xử lý xong!\nFile Excel được lưu tại:\n{output_file}")
        except Exception as e:
            self.log(f"[LỖI] Không thể lưu file Excel: {e}")
            
        self.reset_button()

    def reset_button(self):
        self.btn_start.config(state="normal", text="BẮT ĐẦU ĐỌC ẢNH")

if __name__ == "__main__":
    root = tk.Tk()
    app = OCRApp(root)
    root.mainloop()