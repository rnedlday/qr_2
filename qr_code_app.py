import tkinter as tk
from tkinter import messagebox, filedialog
import os
import io
import tempfile
import subprocess
from datetime import datetime
from qrcode import QRCode, constants
from PIL import Image, ImageTk, ImageDraw, ImageFilter
import pyperclip

class DraggableWindow(tk.Toplevel):
    """드래그 가능한 독립적인 QR 코드 생성기 창"""
    
    window_count = 0
    max_windows = 5
    
    def __init__(self, parent):
        super().__init__(parent)
        DraggableWindow.window_count += 1
        self.window_id = DraggableWindow.window_count
        
        self.title(f"QR CODE GENERATOR #{self.window_id}")
        self.geometry("650x700")
        self.configure(bg="#000000")
        
        self.drag_data = {"x": 0, "y": 0}
        self.qr_image = None
        self.qr_photo = None
        
        # 타이틀 바 - 고전 게임 느낌
        title_bar = tk.Frame(self, bg="#FFFF00", height=35)
        title_bar.pack(fill=tk.X)
        title_bar.pack_propagate(False)
        
        title_label = tk.Label(
            title_bar, 
            text=f">> QR GENERATOR #{self.window_id} <<", 
            bg="#FFFF00", 
            fg="#000000",
            font=("Courier New", 12, "bold")
        )
        title_label.pack(side=tk.LEFT, padx=5, pady=5)
        
        close_btn = tk.Button(
            title_bar,
            text="X",
            bg="#FF0000",
            fg="#FFFF00",
            font=("Courier New", 14, "bold"),
            relief=tk.RAISED,
            bd=3,
            padx=5,
            command=self.close_window
        )
        close_btn.pack(side=tk.RIGHT, padx=3, pady=3)
        
        title_bar.bind("<Button-1>", self.start_drag)
        title_bar.bind("<B1-Motion>", self.drag_window)
        title_label.bind("<Button-1>", self.start_drag)
        title_label.bind("<B1-Motion>", self.drag_window)
        
        # 메인 컨텐츠 - 검은 배경
        main_frame = tk.Frame(self, bg="#000000", relief=tk.RAISED, bd=3)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # 입력 정보
        input_frame = tk.LabelFrame(
            main_frame, 
            text=" 입력 ", 
            bg="#000000",
            fg="#00FF00",
            font=("Courier New", 9, "bold"),
            relief=tk.RAISED,
            bd=2
        )
        input_frame.pack(fill=tk.X, padx=5, pady=5)
        
        url_label = tk.Label(
            input_frame,
            text=">> URL 또는 텍스트:",
            bg="#000000",
            fg="#00FF00",
            font=("Courier New", 9, "bold")
        )
        url_label.pack(anchor=tk.W, padx=5, pady=3)
        
        self.url_entry = tk.Entry(
            input_frame,
            width=55,
            font=("Courier New", 8),
            relief=tk.SUNKEN,
            bd=2,
            bg="#001100",
            fg="#00FF00",
            insertbackground="#00FF00"
        )
        self.url_entry.pack(fill=tk.X, padx=5, pady=5)
        self.url_entry.bind("<Return>", lambda e: self.generate_qr())
        
        # 버튼
        button_frame = tk.Frame(main_frame, bg="#000000")
        button_frame.pack(fill=tk.X, padx=5, pady=5)
        
        generate_btn = tk.Button(
            button_frame,
            text="[생성]",
            command=self.generate_qr,
            bg="#00FF00",
            fg="#000000",
            relief=tk.RAISED,
            bd=3,
            font=("Courier New", 8, "bold"),
            width=12,
            activebackground="#FFFF00",
            activeforeground="#000000"
        )
        generate_btn.pack(side=tk.LEFT, padx=2)
        
        save_btn = tk.Button(
            button_frame,
            text="[저장]",
            command=self.save_qr,
            bg="#0080FF",
            fg="#FFFF00",
            relief=tk.RAISED,
            bd=3,
            font=("Courier New", 8, "bold"),
            width=12,
            activebackground="#00FFFF",
            activeforeground="#000000"
        )
        save_btn.pack(side=tk.LEFT, padx=2)
        
        copy_btn = tk.Button(
            button_frame,
            text="[복사]",
            command=self.copy_to_clipboard,
            bg="#00AA00",
            fg="#FFFF00",
            relief=tk.RAISED,
            bd=3,
            font=("Courier New", 8, "bold"),
            width=12,
            activebackground="#00FF00",
            activeforeground="#000000"
        )
        copy_btn.pack(side=tk.LEFT, padx=2)
        
        clear_btn = tk.Button(
            button_frame,
            text="[초기화]",
            command=self.clear_all,
            bg="#FF0000",
            fg="#FFFF00",
            relief=tk.RAISED,
            bd=3,
            font=("Courier New", 8, "bold"),
            width=12,
            activebackground="#FF8800",
            activeforeground="#000000"
        )
        clear_btn.pack(side=tk.LEFT, padx=2)
        
        # 미리보기
        image_frame = tk.LabelFrame(
            main_frame,
            text=" QR코드 ",
            bg="#000000",
            fg="#FFFF00",
            font=("Courier New", 9, "bold"),
            relief=tk.RAISED,
            bd=2
        )
        image_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.image_label = tk.Label(
            image_frame,
            text="[ QR 코드가 여기에 표시됩니다 ]",
            bg="#000000",
            fg="#00FF00",
            font=("Courier New", 8),
            relief=tk.SUNKEN,
            bd=2
        )
        self.image_label.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)
        
        # 상태
        status_frame = tk.Frame(main_frame, bg="#000000")
        status_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.status_label = tk.Label(
            status_frame,
            text=">> 준비 완료",
            bg="#000000",
            fg="#00FF00",
            font=("Courier New", 7, "bold")
        )
        self.status_label.pack(anchor=tk.W)
    
    def start_drag(self, event):
        self.drag_data["x"] = event.x_root - self.winfo_x()
        self.drag_data["y"] = event.y_root - self.winfo_y()
    
    def drag_window(self, event):
        x = event.x_root - self.drag_data["x"]
        y = event.y_root - self.drag_data["y"]
        self.geometry(f"+{x}+{y}")
    
    def generate_qr(self):
        url = self.url_entry.get().strip()
        
        if not url:
            messagebox.showwarning("경고", "URL 또는 텍스트를 입력해주세요!")
            return
        
        try:
            qr = QRCode(
                version=1,
                error_correction=constants.ERROR_CORRECT_L,
                box_size=10,
                border=2,
            )
            qr.add_data(url)
            qr.make(fit=True)
            
            # 기본 QR 코드 생성
            base_qr = qr.make_image(fill_color="black", back_color="white")
            
            # QR 코드를 고전 게임 스타일로 꾸미기
            self.qr_image = self.decorate_qr(base_qr)
            
            display_image = self.qr_image.copy()
            display_image.thumbnail((350, 350), Image.LANCZOS)
            self.qr_photo = ImageTk.PhotoImage(display_image)
            
            self.image_label.config(image=self.qr_photo, text="")
            
            self.status_label.config(
                text=f">> QR 코드 생성됨! [{len(url)}자]",
                fg="#00FF00"
            )
            
        except Exception as e:
            messagebox.showerror("오류", f"QR 생성 실패:\n{str(e)}")
            self.status_label.config(text=">> 오류!", fg="#FF0000")
    
    def decorate_qr(self, qr_image):
        """QR 코드를 고전 게임 스타일로 꾸미기"""
        # QR 코드 크기 확대
        size = qr_image.size
        decorated = qr_image.resize((size[0] * 3, size[1] * 3), Image.NEAREST)
        
        # 테두리 추가
        border_size = 40
        final_size = (size[0] * 3 + border_size * 2, size[1] * 3 + border_size * 2)
        
        # 검은색 배경
        bordered = Image.new('RGB', final_size, '#000000')
        bordered.paste(decorated, (border_size, border_size))
        
        draw = ImageDraw.Draw(bordered)
        
        # 1단계: 외부 테두리 (노란색 - 게임 스타일)
        draw.rectangle(
            [(5, 5), (final_size[0]-6, final_size[1]-6)],
            outline='#FFFF00',
            width=4
        )
        
        # 2단계: 내부 테두리 (초록색)
        draw.rectangle(
            [(15, 15), (final_size[0]-16, final_size[1]-16)],
            outline='#00FF00',
            width=3
        )
        
        # 3단계: QR 코드 주변 테두리 (파란색 네온)
        qr_border = border_size - 8
        draw.rectangle(
            [(qr_border, qr_border), 
             (final_size[0]-qr_border+1, final_size[1]-qr_border+1)],
            outline='#0080FF',
            width=2
        )
        
        # 4단계: 4개 코너 장식 (픽셀 아트 스타일)
        corner_size = 30
        corner_offset = 20
        
        # 좌상단
        draw.rectangle(
            [(corner_offset, corner_offset), 
             (corner_offset + corner_size, corner_offset + corner_size)],
            fill='#FF0000',
            outline='#FFFF00'
        )
        draw.rectangle(
            [(corner_offset + 5, corner_offset + 5), 
             (corner_offset + corner_size - 5, corner_offset + corner_size - 5)],
            outline='#00FF00',
            width=2
        )
        
        # 우상단
        draw.rectangle(
            [(final_size[0] - corner_offset - corner_size, corner_offset), 
             (final_size[0] - corner_offset, corner_offset + corner_size)],
            fill='#FF0000',
            outline='#FFFF00'
        )
        draw.rectangle(
            [(final_size[0] - corner_offset - corner_size + 5, corner_offset + 5), 
             (final_size[0] - corner_offset - 5, corner_offset + corner_size - 5)],
            outline='#00FF00',
            width=2
        )
        
        # 좌하단
        draw.rectangle(
            [(corner_offset, final_size[1] - corner_offset - corner_size), 
             (corner_offset + corner_size, final_size[1] - corner_offset)],
            fill='#FF0000',
            outline='#FFFF00'
        )
        draw.rectangle(
            [(corner_offset + 5, final_size[1] - corner_offset - corner_size + 5), 
             (corner_offset + corner_size - 5, final_size[1] - corner_offset - 5)],
            outline='#00FF00',
            width=2
        )
        
        # 우하단
        draw.rectangle(
            [(final_size[0] - corner_offset - corner_size, final_size[1] - corner_offset - corner_size), 
             (final_size[0] - corner_offset, final_size[1] - corner_offset)],
            fill='#FF0000',
            outline='#FFFF00'
        )
        draw.rectangle(
            [(final_size[0] - corner_offset - corner_size + 5, final_size[1] - corner_offset - corner_size + 5), 
             (final_size[0] - corner_offset - 5, final_size[1] - corner_offset - 5)],
            outline='#00FF00',
            width=2
        )
        
        # 5단계: 테두리 패턴 (픽셀 아트)
        pattern_size = 8
        pattern_color = '#0080FF'
        
        # 상단 패턴
        for x in range(border_size + 20, final_size[0] - border_size - 20, pattern_size * 3):
            draw.rectangle(
                [(x, 25), (x + pattern_size, 35)],
                fill=pattern_color
            )
        
        # 하단 패턴
        for x in range(border_size + 20, final_size[0] - border_size - 20, pattern_size * 3):
            draw.rectangle(
                [(x, final_size[1] - 35), (x + pattern_size, final_size[1] - 25)],
                fill=pattern_color
            )
        
        # 좌측 패턴
        for y in range(border_size + 20, final_size[1] - border_size - 20, pattern_size * 3):
            draw.rectangle(
                [(25, y), (35, y + pattern_size)],
                fill=pattern_color
            )
        
        # 우측 패턴
        for y in range(border_size + 20, final_size[1] - border_size - 20, pattern_size * 3):
            draw.rectangle(
                [(final_size[0] - 35, y), (final_size[0] - 25, y + pattern_size)],
                fill=pattern_color
            )
        
        return bordered
    
    def save_qr(self):
        if self.qr_image is None:
            messagebox.showwarning("경고", "먼저 QR 코드를 생성하세요!")
            return
        
        try:
            # 바탕화면 경로 자동 설정
            desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
            
            # Desktop 폴더가 없으면 생성
            if not os.path.exists(desktop_path):
                os.makedirs(desktop_path)
            
            # 자동으로 파일 이름 생성 (타임스탐프 사용)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"qr_{timestamp}.png"
            file_path = os.path.join(desktop_path, filename)
            
            self.qr_image.save(file_path)
            messagebox.showinfo("성공", f"바탕화면에 저장 완료!\n\n파일명: {filename}")
            self.status_label.config(
                text=f">> 바탕화면에 저장됨: {filename}",
                fg="#00FF00"
            )
        except Exception as e:
            messagebox.showerror("오류", f"저장 실패:\n{str(e)}")
            self.status_label.config(text=">> 오류!", fg="#FF0000")
    
    def copy_to_clipboard(self):
        """QR 코드 이미지를 클립보드에 복사"""
        if self.qr_image is None:
            messagebox.showwarning("경고", "먼저 QR 코드를 생성하세요!")
            return
        
        try:
            # 임시 파일 생성
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
                tmp_path = tmp_file.name
                self.qr_image.save(tmp_path)
            
            # Windows 클립보드에 이미지 복사
            try:
                # PowerShell을 사용해서 클립보드에 이미지 복사
                cmd = f"""
                Add-Type -AssemblyName System.Windows.Forms
                $img = [System.Drawing.Image]::FromFile('{tmp_path}')
                [System.Windows.Forms.Clipboard]::SetImage($img)
                """
                subprocess.run(['powershell', '-Command', cmd], check=True, capture_output=True)
                
                messagebox.showinfo("성공", "QR 코드가 클립보드에 복사되었습니다!")
                self.status_label.config(
                    text=">> 클립보드 복사 완료",
                    fg="#00FF00"
                )
            finally:
                # 임시 파일 삭제
                try:
                    os.unlink(tmp_path)
                except:
                    pass
                    
        except Exception as e:
            messagebox.showerror("오류", f"클립보드 복사 실패:\n{str(e)}")
            self.status_label.config(text=">> 오류!", fg="#FF0000")
    
    def clear_all(self):
        self.url_entry.delete(0, tk.END)
        self.image_label.config(image="", text="[ QR 코드가 여기에 표시됩니다 ]")
        self.qr_image = None
        self.qr_photo = None
        self.status_label.config(text=">> 초기화됨", fg="#FFFF00")
    
    def close_window(self):
        DraggableWindow.window_count -= 1
        self.destroy()


class MainApp(tk.Tk):
    """메인 애플리케이션"""
    
    def __init__(self):
        super().__init__()
        self.title("QR CODE GENERATOR")
        self.geometry("400x250")
        self.configure(bg="#000000")
        
        # 타이틀 바
        title_bar = tk.Frame(self, bg="#FFFF00", height=35)
        title_bar.pack(fill=tk.X)
        title_bar.pack_propagate(False)
        
        title_label = tk.Label(
            title_bar,
            text=">> QR CODE GENERATOR STATION <<",
            bg="#FFFF00",
            fg="#000000",
            font=("Courier New", 11, "bold")
        )
        title_label.pack(side=tk.LEFT, padx=5, pady=5)
        
        # 메인 컨텐츠
        main_frame = tk.Frame(self, bg="#000000", relief=tk.RAISED, bd=3)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        info_label = tk.Label(
            main_frame,
            text="[ 창 관리자 ]",
            bg="#000000",
            fg="#00FF00",
            font=("Courier New", 9, "bold")
        )
        info_label.pack(padx=10, pady=10)
        
        # 상태 표시
        status_frame = tk.Frame(main_frame, bg="#000000")
        status_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.status_label = tk.Label(
            status_frame,
            text=">> 창: 0/5",
            bg="#000000",
            fg="#00FF00",
            font=("Courier New", 9, "bold")
        )
        self.status_label.pack(anchor=tk.W)
        
        # 버튼
        button_frame = tk.Frame(main_frame, bg="#000000")
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        new_window_btn = tk.Button(
            button_frame,
            text="[ 새 창 만들기 ]",
            command=self.create_new_window,
            bg="#00FF00",
            fg="#000000",
            relief=tk.RAISED,
            bd=3,
            font=("Courier New", 9, "bold"),
            width=35,
            activebackground="#FFFF00",
            activeforeground="#000000"
        )
        new_window_btn.pack(pady=5)
        
        self.update_status()
    
    def create_new_window(self):
        if DraggableWindow.window_count >= DraggableWindow.max_windows:
            messagebox.showwarning(
                "경고",
                f"최대 {DraggableWindow.max_windows}개의 창만 생성 가능합니다!"
            )
            return
        
        new_window = DraggableWindow(self)
        offset = DraggableWindow.window_count * 30
        new_window.geometry(f"+{100+offset}+{100+offset}")
    
    def update_status(self):
        self.status_label.config(
            text=f">> 창: {DraggableWindow.window_count}/{DraggableWindow.max_windows}"
        )
        self.after(500, self.update_status)


def main():
    app = MainApp()
    app.mainloop()


if __name__ == "__main__":
    main()
