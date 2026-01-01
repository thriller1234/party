"""
ビンゴ大会 数字抽選システム
ガラガラ抽選、ガチャガチャ、かめはめ波、スロットの4つの演出モードを搭載
"""

import tkinter as tk
from tkinter import ttk, messagebox
import random
import math
from PIL import Image, ImageTk, ImageDraw
import time
import os

class BingoLottery:
    def __init__(self, root):
        self.root = root
        self.root.title("ビンゴ抽選システム")
        self.root.geometry("1000x700")
        self.root.configure(bg="#2C3E50")
        
        # 設定値（ここを変更すると最大数を変更できます）
        self.MAX_NUMBER = 75
        
        # 抽選状態
        self.used_numbers = set()
        self.current_number = None
        self.is_animating = False
        self.animation_mode = "gacha"  # "gacha", "galagala", "kamehameha", or "slot"
        
        # アニメーション用変数
        self.animation_frame = 0
        self.rotation_angle = 0
        
        # かめはめ波用の画像を読み込み
        self.kamehameha_images = []
        self.load_kamehameha_images()
        self.current_kamehameha_image = None
        
        # スロット用変数
        self.slot_reels = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]  # 3列×3行
        self.slot_speeds = [0, 0, 0]  # 各リールの回転速度
        self.winning_line_idx = None  # 当選ライン番号
        
        self.setup_ui()
    
    def load_kamehameha_images(self):
        """かめはめ波の画像を読み込み"""
        try:
            for i in range(1, 4):
                img_path = f"pics/kamehameha{i}.jpg"
                if os.path.exists(img_path):
                    img = Image.open(img_path)
                    # 画像をリサイズ（キャラクターが左側に表示されるように）
                    img = img.resize((300, 350), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    self.kamehameha_images.append(photo)
        except Exception as e:
            print(f"画像読み込みエラー: {e}")
        
    def setup_ui(self):
        """UIのセットアップ"""
        # タイトル
        title_frame = tk.Frame(self.root, bg="#2C3E50")
        title_frame.pack(pady=20)
        
        title_label = tk.Label(
            title_frame,
            text="🎉 ビンゴ抽選システム 🎉",
            font=("Arial", 32, "bold"),
            bg="#2C3E50",
            fg="#ECF0F1"
        )
        title_label.pack()
        
        # モード選択フレーム
        mode_frame = tk.Frame(self.root, bg="#2C3E50")
        mode_frame.pack(pady=10)
        
        tk.Label(
            mode_frame,
            text="演出モード:",
            font=("Arial", 14),
            bg="#2C3E50",
            fg="#ECF0F1"
        ).pack(side=tk.LEFT, padx=10)
        
        self.mode_var = tk.StringVar(value="gacha")
        
        gacha_radio = tk.Radiobutton(
            mode_frame,
            text="🎰 ガチャガチャ",
            variable=self.mode_var,
            value="gacha",
            font=("Arial", 12),
            bg="#2C3E50",
            fg="#ECF0F1",
            selectcolor="#34495E",
            activebackground="#2C3E50",
            activeforeground="#ECF0F1",
            command=self.change_mode
        )
        gacha_radio.pack(side=tk.LEFT, padx=10)
        
        galagala_radio = tk.Radiobutton(
            mode_frame,
            text="🎪 ガラガラ抽選",
            variable=self.mode_var,
            value="galagala",
            font=("Arial", 12),
            bg="#2C3E50",
            fg="#ECF0F1",
            selectcolor="#34495E",
            activebackground="#2C3E50",
            activeforeground="#ECF0F1",
            command=self.change_mode
        )
        galagala_radio.pack(side=tk.LEFT, padx=10)
        
        kamehameha_radio = tk.Radiobutton(
            mode_frame,
            text="🐉 かめはめ波",
            variable=self.mode_var,
            value="kamehameha",
            font=("Arial", 12),
            bg="#2C3E50",
            fg="#ECF0F1",
            selectcolor="#34495E",
            activebackground="#2C3E50",
            activeforeground="#ECF0F1",
            command=self.change_mode
        )
        kamehameha_radio.pack(side=tk.LEFT, padx=10)
        
        slot_radio = tk.Radiobutton(
            mode_frame,
            text="🎰 スロット",
            variable=self.mode_var,
            value="slot",
            font=("Arial", 12),
            bg="#2C3E50",
            fg="#ECF0F1",
            selectcolor="#34495E",
            activebackground="#2C3E50",
            activeforeground="#ECF0F1",
            command=self.change_mode
        )
        slot_radio.pack(side=tk.LEFT, padx=10)
        
        # アニメーション表示エリア
        self.canvas = tk.Canvas(
            self.root,
            width=600,
            height=350,
            bg="#34495E",
            highlightthickness=0
        )
        self.canvas.pack(pady=20)
        
        # 当選番号表示
        self.number_label = tk.Label(
            self.root,
            text="抽選ボタンを押してください",
            font=("Arial", 72, "bold"),
            bg="#2C3E50",
            fg="#F39C12"
        )
        self.number_label.pack(pady=20)
        
        # ボタンフレーム
        button_frame = tk.Frame(self.root, bg="#2C3E50")
        button_frame.pack(pady=10)
        
        self.draw_button = tk.Button(
            button_frame,
            text="🎲 抽選開始",
            font=("Arial", 16, "bold"),
            bg="#27AE60",
            fg="white",
            activebackground="#229954",
            activeforeground="white",
            padx=30,
            pady=15,
            command=self.start_lottery,
            cursor="hand2"
        )
        self.draw_button.pack(side=tk.LEFT, padx=10)
        
        reset_button = tk.Button(
            button_frame,
            text="🔄 リセット",
            font=("Arial", 16, "bold"),
            bg="#E74C3C",
            fg="white",
            activebackground="#C0392B",
            activeforeground="white",
            padx=30,
            pady=15,
            command=self.reset_lottery,
            cursor="hand2"
        )
        reset_button.pack(side=tk.LEFT, padx=10)
        
        # 履歴表示フレーム
        history_frame = tk.Frame(self.root, bg="#2C3E50")
        history_frame.pack(pady=10, fill=tk.BOTH, expand=True)
        
        tk.Label(
            history_frame,
            text=f"抽選履歴 (残り: {self.MAX_NUMBER}個)",
            font=("Arial", 18, "bold"),
            bg="#2C3E50",
            fg="#ECF0F1"
        ).pack()
        
        self.history_label = tk.Label(
            history_frame,
            text="",
            font=("Arial", 22),
            bg="#34495E",
            fg="#ECF0F1",
            wraplength=900,
            justify=tk.LEFT,
            padx=10,
            pady=10
        )
        self.history_label.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        
        # 初期描画
        self.draw_initial_state()
    
    def change_mode(self):
        """モード変更時の処理"""
        self.animation_mode = self.mode_var.get()
        if not self.is_animating:
            self.draw_initial_state()
    
    def draw_initial_state(self):
        """初期状態の描画"""
        self.canvas.delete("all")
        
        if self.animation_mode == "gacha":
            self.draw_gacha_machine()
        elif self.animation_mode == "galagala":
            self.draw_galagala_machine()
        elif self.animation_mode == "kamehameha":
            self.draw_kamehameha_scene()
        else:
            self.draw_slot_machine()
    
    def draw_gacha_machine(self, coin_y=None, handle_angle=0, ball_pos=None):
        """ガチャガチャマシンの描画"""
        self.canvas.delete("all")
        
        # ガチャガチャ本体（上部の球体）
        self.canvas.create_oval(200, 50, 400, 200, fill="#E8F8F5", outline="#1ABC9C", width=3)
        
        # 中の球（カプセル）たち
        if ball_pos is None:
            for i in range(8):
                x = 250 + random.randint(-30, 30)
                y = 100 + random.randint(-30, 30)
                color = random.choice(["#E74C3C", "#3498DB", "#F39C12", "#9B59B6", "#2ECC71"])
                self.canvas.create_oval(x-10, y-10, x+10, y+10, fill=color, outline="white", width=2)
        
        # 本体（下部）
        self.canvas.create_rectangle(220, 200, 380, 280, fill="#E74C3C", outline="#C0392B", width=3)
        
        # コイン投入口
        self.canvas.create_rectangle(240, 210, 280, 230, fill="#34495E", outline="#2C3E50", width=2)
        self.canvas.create_text(260, 220, text="100円", font=("Arial", 8, "bold"), fill="white")
        
        # コインのアニメーション
        if coin_y is not None:
            self.canvas.create_oval(250, coin_y, 270, coin_y+20, fill="#F39C12", outline="#D68910", width=2)
            self.canvas.create_text(260, coin_y+10, text="¥", font=("Arial", 10, "bold"), fill="white")
        
        # ハンドル
        handle_x = 350
        handle_y = 240
        handle_end_x = handle_x + 30 * math.cos(math.radians(handle_angle))
        handle_end_y = handle_y + 30 * math.sin(math.radians(handle_angle))
        
        self.canvas.create_line(handle_x, handle_y, handle_end_x, handle_end_y, 
                                fill="#2C3E50", width=8, capstyle=tk.ROUND)
        self.canvas.create_oval(handle_end_x-8, handle_end_y-8, handle_end_x+8, handle_end_y+8, 
                                fill="#E74C3C", outline="#C0392B", width=2)
        
        # 取り出し口
        self.canvas.create_arc(240, 260, 360, 320, start=180, extent=180, 
                               fill="#34495E", outline="#2C3E50", width=2, style=tk.CHORD)
        
        # 出てくる球（カプセル）
        if ball_pos is not None:
            ball_x, ball_y = ball_pos
            # カプセル上部
            self.canvas.create_oval(ball_x-20, ball_y-20, ball_x+20, ball_y, 
                                    fill="#3498DB", outline="white", width=2)
            # カプセル下部
            self.canvas.create_oval(ball_x-20, ball_y, ball_x+20, ball_y+20, 
                                    fill="#E74C3C", outline="white", width=2)
    
    def draw_galagala_machine(self, rotation=0, ball_pos=None):
        """ガラガラ抽選機の描画"""
        self.canvas.delete("all")
        
        # 台座
        self.canvas.create_rectangle(200, 280, 400, 320, fill="#8B4513", outline="#654321", width=3)
        
        # 支柱
        self.canvas.create_rectangle(285, 200, 315, 280, fill="#A0522D", outline="#654321", width=2)
        
        # ドラム（回転する部分）
        center_x, center_y = 300, 150
        drum_radius = 80
        
        # ドラムの外枠
        self.canvas.create_oval(
            center_x - drum_radius, center_y - drum_radius,
            center_x + drum_radius, center_y + drum_radius,
            fill="#FFE4B5", outline="#D2691E", width=4
        )
        
        # ドラムの格子（回転）
        for i in range(6):
            angle = rotation + i * 60
            x1 = center_x + drum_radius * 0.3 * math.cos(math.radians(angle))
            y1 = center_y + drum_radius * 0.3 * math.sin(math.radians(angle))
            x2 = center_x + drum_radius * 0.9 * math.cos(math.radians(angle))
            y2 = center_y + drum_radius * 0.9 * math.sin(math.radians(angle))
            self.canvas.create_line(x1, y1, x2, y2, fill="#D2691E", width=2)
        
        # 中の球たち（回転）
        if ball_pos is None:
            for i in range(10):
                angle = rotation + i * 36
                distance = drum_radius * 0.6
                x = center_x + distance * math.cos(math.radians(angle))
                y = center_y + distance * math.sin(math.radians(angle))
                color = random.choice(["#E74C3C", "#3498DB", "#F39C12", "#9B59B6", "#2ECC71"])
                self.canvas.create_oval(x-8, y-8, x+8, y+8, fill=color, outline="white", width=2)
        
        # ハンドル
        handle_angle = rotation
        handle_x = center_x + 100
        handle_y = center_y
        handle_end_x = handle_x + 40 * math.cos(math.radians(handle_angle))
        handle_end_y = handle_y + 40 * math.sin(math.radians(handle_angle))
        
        self.canvas.create_line(center_x + drum_radius, center_y, handle_x, handle_y,
                                fill="#8B4513", width=6)
        self.canvas.create_line(handle_x, handle_y, handle_end_x, handle_end_y,
                                fill="#8B4513", width=6, capstyle=tk.ROUND)
        self.canvas.create_oval(handle_end_x-10, handle_end_y-10, handle_end_x+10, handle_end_y+10,
                                fill="#CD853F", outline="#8B4513", width=2)
        
        # 出口
        self.canvas.create_polygon(
            center_x - 30, center_y + drum_radius,
            center_x + 30, center_y + drum_radius,
            center_x + 20, center_y + drum_radius + 30,
            center_x - 20, center_y + drum_radius + 30,
            fill="#D2691E", outline="#8B4513", width=2
        )
        
        # 出てくる球
        if ball_pos is not None:
            ball_x, ball_y = ball_pos
            self.canvas.create_oval(ball_x-15, ball_y-15, ball_x+15, ball_y+15,
                                    fill="#F39C12", outline="white", width=3)
    
    def draw_kamehameha_scene(self, beam_length=0, rock_crack=0, show_number=False):
        """かめはめ波シーンの描画"""
        self.canvas.delete("all")
        
        # 背景（空）
        self.canvas.create_rectangle(0, 0, 600, 350, fill="#87CEEB", outline="")
        
        # 地面
        self.canvas.create_rectangle(0, 300, 600, 350, fill="#8B7355", outline="")
        self.canvas.create_rectangle(0, 290, 600, 300, fill="#A0826D", outline="")
        
        # ランダムに選ばれたかめはめ波画像を表示
        if self.kamehameha_images and self.current_kamehameha_image:
            self.canvas.create_image(0, 0, image=self.current_kamehameha_image, anchor=tk.NW)
        
        # かめはめ波ビーム（右方向）
        if beam_length > 0:
            # ビームのグラデーション効果
            for i in range(5):
                beam_width = 40 - i * 6
                beam_color_intensity = 255 - i * 30
                color = f"#{beam_color_intensity:02x}{beam_color_intensity:02x}FF"
                self.canvas.create_oval(
                    280, 175 - beam_width//2,
                    280 + beam_length, 175 + beam_width//2,
                    fill=color, outline="", tags="beam"
                )
            
            # ビームの中心（白く光る部分）
            self.canvas.create_oval(
                280, 160,
                280 + beam_length, 190,
                fill="white", outline="", tags="beam"
            )
        
        # 岩（右側）
        rock_x = 480
        rock_y = 220
        
        if rock_crack == 0:
            # 無傷の岩
            self.canvas.create_oval(rock_x-50, rock_y-50, rock_x+50, rock_y+50,
                                    fill="#696969", outline="#4A4A4A", width=3)
            self.canvas.create_oval(rock_x-40, rock_y-40, rock_x-10, rock_y-10,
                                    fill="#808080", outline="")
            self.canvas.create_oval(rock_x+10, rock_y+10, rock_x+35, rock_y+35,
                                    fill="#808080", outline="")
        elif rock_crack < 10:
            # ヒビが入る岩
            self.canvas.create_oval(rock_x-50, rock_y-50, rock_x+50, rock_y+50,
                                    fill="#696969", outline="#4A4A4A", width=3)
            # ヒビ
            crack_offset = rock_crack * 2
            self.canvas.create_line(rock_x, rock_y-50, rock_x-crack_offset, rock_y,
                                    fill="#FFD700", width=3)
            self.canvas.create_line(rock_x, rock_y-50, rock_x+crack_offset, rock_y,
                                    fill="#FFD700", width=3)
            self.canvas.create_line(rock_x-crack_offset, rock_y, rock_x-crack_offset*2, rock_y+50,
                                    fill="#FFD700", width=3)
            self.canvas.create_line(rock_x+crack_offset, rock_y, rock_x+crack_offset*2, rock_y+50,
                                    fill="#FFD700", width=3)
        else:
            # 岩が砕ける
            fragments = [
                (rock_x-30, rock_y-40, -15, -15),
                (rock_x+30, rock_y-40, 15, -15),
                (rock_x-40, rock_y, -20, 0),
                (rock_x+40, rock_y, 20, 0),
                (rock_x-20, rock_y+30, -10, 15),
                (rock_x+20, rock_y+30, 10, 15),
            ]
            
            for fx, fy, dx, dy in fragments:
                offset = (rock_crack - 10) * 3
                new_x = fx + dx * offset / 10
                new_y = fy + dy * offset / 10
                self.canvas.create_oval(new_x-15, new_y-15, new_x+15, new_y+15,
                                        fill="#696969", outline="#4A4A4A", width=2)
            
            # 数字が現れる（金色の光）
            if show_number:
                self.canvas.create_oval(rock_x-40, rock_y-40, rock_x+40, rock_y+40,
                                        fill="#FFD700", outline="#FFA500", width=3)
                self.canvas.create_text(rock_x, rock_y,
                                        text=str(self.current_number),
                                        font=("Arial", 48, "bold"),
                                        fill="white")
    
    def draw_slot_machine(self, spinning=False, highlight_line=None):
        """スロットマシンの描画"""
        self.canvas.delete("all")
        
        # 背景
        self.canvas.create_rectangle(0, 0, 600, 350, fill="#1a1a2e", outline="")
        
        # スロットマシン本体
        self.canvas.create_rectangle(100, 30, 500, 320, fill="#16213e", outline="#0f3460", width=4)
        
        # タイトル部分
        self.canvas.create_rectangle(120, 50, 480, 90, fill="#e94560", outline="#c81e3a", width=3)
        self.canvas.create_text(300, 70, text="🎰 SLOT 🎰", font=("Arial", 24, "bold"), fill="white")
        
        # スロット表示エリア（3×3グリッド）
        slot_start_x = 140
        slot_start_y = 110
        cell_width = 100
        cell_height = 60
        
        # 背景の枠
        self.canvas.create_rectangle(
            slot_start_x - 10, slot_start_y - 10,
            slot_start_x + cell_width * 3 + 10, slot_start_y + cell_height * 3 + 10,
            fill="#0f3460", outline="#e94560", width=4
        )
        
        # 5つのラインを描画（薄く）
        line_color = "#555555"
        line_width = 2
        
        # 横3本
        for row in range(3):
            y = slot_start_y + cell_height * row + cell_height // 2
            self.canvas.create_line(
                slot_start_x, y,
                slot_start_x + cell_width * 3, y,
                fill=line_color, width=line_width, dash=(5, 5), tags="line"
            )
        
        # 斜め2本
        self.canvas.create_line(
            slot_start_x, slot_start_y + cell_height // 2,
            slot_start_x + cell_width * 3, slot_start_y + cell_height * 3 - cell_height // 2,
            fill=line_color, width=line_width, dash=(5, 5), tags="line"
        )
        self.canvas.create_line(
            slot_start_x, slot_start_y + cell_height * 3 - cell_height // 2,
            slot_start_x + cell_width * 3, slot_start_y + cell_height // 2,
            fill=line_color, width=line_width, dash=(5, 5), tags="line"
        )
        
        # 当たりラインをハイライト
        if highlight_line is not None:
            highlight_color = "#FFD700"
            highlight_width = 4
            
            if highlight_line == 0:  # 上段横
                y = slot_start_y + cell_height // 2
                self.canvas.create_line(
                    slot_start_x, y, slot_start_x + cell_width * 3, y,
                    fill=highlight_color, width=highlight_width, tags="highlight"
                )
            elif highlight_line == 1:  # 中段横
                y = slot_start_y + cell_height + cell_height // 2
                self.canvas.create_line(
                    slot_start_x, y, slot_start_x + cell_width * 3, y,
                    fill=highlight_color, width=highlight_width, tags="highlight"
                )
            elif highlight_line == 2:  # 下段横
                y = slot_start_y + cell_height * 2 + cell_height // 2
                self.canvas.create_line(
                    slot_start_x, y, slot_start_x + cell_width * 3, y,
                    fill=highlight_color, width=highlight_width, tags="highlight"
                )
            elif highlight_line == 3:  # 左上から右下
                self.canvas.create_line(
                    slot_start_x, slot_start_y + cell_height // 2,
                    slot_start_x + cell_width * 3, slot_start_y + cell_height * 3 - cell_height // 2,
                    fill=highlight_color, width=highlight_width, tags="highlight"
                )
            elif highlight_line == 4:  # 左下から右上
                self.canvas.create_line(
                    slot_start_x, slot_start_y + cell_height * 3 - cell_height // 2,
                    slot_start_x + cell_width * 3, slot_start_y + cell_height // 2,
                    fill=highlight_color, width=highlight_width, tags="highlight"
                )
        
        # 各セルに数字を描画
        for col in range(3):
            for row in range(3):
                x = slot_start_x + col * cell_width
                y = slot_start_y + row * cell_height
                
                # セルの枠
                self.canvas.create_rectangle(
                    x, y, x + cell_width, y + cell_height,
                    fill="#16213e", outline="#0f3460", width=2
                )
                
                # 数字
                number = self.slot_reels[col][row]
                
                # 当選ラインの数字をハイライト
                is_winning_cell = False
                if not spinning and highlight_line is not None:
                    # 当選ラインの定義
                    winning_lines = [
                        [(0, 0), (1, 0), (2, 0)],  # 上段横
                        [(0, 1), (1, 1), (2, 1)],  # 中段横
                        [(0, 2), (1, 2), (2, 2)],  # 下段横
                        [(0, 0), (1, 1), (2, 2)],  # 左上から右下
                        [(0, 2), (1, 1), (2, 0)],  # 左下から右上
                    ]
                    # 現在のセルが当選ラインに含まれるかチェック
                    if (col, row) in winning_lines[highlight_line]:
                        is_winning_cell = True
                
                if is_winning_cell:
                    text_color = "#FFD700"
                    font_size = 28
                    font_weight = "bold"
                else:
                    text_color = "#ffffff"
                    font_size = 24
                    font_weight = "normal"
                
                self.canvas.create_text(
                    x + cell_width // 2, y + cell_height // 2,
                    text=str(number),
                    font=("Arial", font_size, font_weight),
                    fill=text_color
                )
        
        # レバー
        lever_x = 470
        lever_y = 200
        lever_length = 60
        
        if spinning:
            # レバーが下がった状態
            self.canvas.create_line(
                lever_x, lever_y, lever_x, lever_y + lever_length,
                fill="#e94560", width=8, capstyle=tk.ROUND
            )
            self.canvas.create_oval(
                lever_x - 12, lever_y + lever_length - 12,
                lever_x + 12, lever_y + lever_length + 12,
                fill="#ff6b6b", outline="#c81e3a", width=3
            )
        else:
            # レバーが上がった状態
            self.canvas.create_line(
                lever_x, lever_y, lever_x + 20, lever_y - 40,
                fill="#e94560", width=8, capstyle=tk.ROUND
            )
            self.canvas.create_oval(
                lever_x + 20 - 12, lever_y - 40 - 12,
                lever_x + 20 + 12, lever_y - 40 + 12,
                fill="#ff6b6b", outline="#c81e3a", width=3
            )
    
    def start_lottery(self):
        """抽選開始"""
        if self.is_animating:
            return
        
        # 残りの数字があるかチェック
        remaining = self.MAX_NUMBER - len(self.used_numbers)
        if remaining == 0:
            messagebox.showinfo("完了", "すべての数字が出ました！\nリセットしてください。")
            return
        
        self.is_animating = True
        self.draw_button.config(state=tk.DISABLED)
        
        # 未使用の数字からランダムに選択
        available_numbers = [i for i in range(1, self.MAX_NUMBER + 1) if i not in self.used_numbers]
        self.current_number = random.choice(available_numbers)
        
        # かめはめ波モードの場合、ランダムに画像を選択
        if self.animation_mode == "kamehameha" and self.kamehameha_images:
            self.current_kamehameha_image = random.choice(self.kamehameha_images)
        
        # アニメーション開始
        if self.animation_mode == "gacha":
            self.animate_gacha()
        elif self.animation_mode == "galagala":
            self.animate_galagala()
        elif self.animation_mode == "kamehameha":
            self.animate_kamehameha()
        else:
            self.animate_slot()
    
    def animate_gacha(self, step=0):
        """ガチャガチャのアニメーション"""
        if step < 10:
            # コイン投入アニメーション
            coin_y = 180 - step * 20
            self.draw_gacha_machine(coin_y=coin_y)
            self.root.after(50, lambda: self.animate_gacha(step + 1))
        elif step < 25:
            # ハンドル回転アニメーション
            handle_angle = (step - 10) * 24  # 360度回転
            self.draw_gacha_machine(handle_angle=handle_angle)
            self.root.after(50, lambda: self.animate_gacha(step + 1))
        elif step < 40:
            # 球が出てくるアニメーション
            ball_y = 280 + (step - 25) * 8
            ball_x = 300
            self.draw_gacha_machine(ball_pos=(ball_x, ball_y))
            self.root.after(50, lambda: self.animate_gacha(step + 1))
        else:
            # 数字表示
            self.show_result()
    
    def animate_galagala(self, step=0):
        """ガラガラ抽選のアニメーション"""
        if step < 30:
            # ドラム回転アニメーション
            rotation = step * 36  # 高速回転
            self.draw_galagala_machine(rotation=rotation)
            self.root.after(50, lambda: self.animate_galagala(step + 1))
        elif step < 45:
            # 球が出てくるアニメーション
            ball_y = 230 + (step - 30) * 10
            ball_x = 300
            self.draw_galagala_machine(rotation=step * 12, ball_pos=(ball_x, ball_y))
            self.root.after(50, lambda: self.animate_galagala(step + 1))
        else:
            # 数字表示
            self.show_result()
    
    def animate_kamehameha(self, step=0):
        """かめはめ波のアニメーション"""
        if step < 15:
            # かめはめ波チャージ（初期画面）
            self.draw_kamehameha_scene()
            self.root.after(50, lambda: self.animate_kamehameha(step + 1))
        elif step < 30:
            # かめはめ波発射！ビームが伸びる
            beam_length = (step - 15) * 15
            self.draw_kamehameha_scene(beam_length=beam_length)
            self.root.after(40, lambda: self.animate_kamehameha(step + 1))
        elif step < 40:
            # 岩にヒビが入る
            rock_crack = step - 30
            self.draw_kamehameha_scene(beam_length=220, rock_crack=rock_crack)
            self.root.after(60, lambda: self.animate_kamehameha(step + 1))
        elif step < 50:
            # 岩が砕けて数字が現れる
            rock_crack = 10 + (step - 40)
            self.draw_kamehameha_scene(beam_length=220, rock_crack=rock_crack, show_number=True)
            self.root.after(60, lambda: self.animate_kamehameha(step + 1))
        else:
            # 数字表示
            self.show_result()
    
    def animate_slot(self, step=0):
        """スロットのアニメーション"""
        if step == 0:
            # 初期化：リールをランダムな数字で埋める
            for col in range(3):
                for row in range(3):
                    self.slot_reels[col][row] = random.randint(1, self.MAX_NUMBER)
            self.slot_speeds = [1, 1, 1]  # 全リール回転中
            
            # 当選ラインを最初に決定（5つのラインのいずれか）
            self.winning_line_idx = random.randint(0, 4)
        
        if step < 20:  # 40から20に短縮
            # 全リール回転中
            for col in range(3):
                # リールを回転（数字をシフト）
                self.slot_reels[col] = [self.slot_reels[col][2]] + self.slot_reels[col][:2]
                # ランダムな数字を補充
                self.slot_reels[col][0] = random.randint(1, self.MAX_NUMBER)
            
            self.draw_slot_machine(spinning=True)
            self.root.after(50, lambda: self.animate_slot(step + 1))
        
        elif step < 28:  # 55から28に短縮（8ステップ）
            # 左リール停止
            if step == 20:
                # 当選ラインに応じて左リールを設定
                winning_lines = [
                    [(0, 0), (1, 0), (2, 0)],  # 上段横
                    [(0, 1), (1, 1), (2, 1)],  # 中段横
                    [(0, 2), (1, 2), (2, 2)],  # 下段横
                    [(0, 0), (1, 1), (2, 2)],  # 左上から右下
                    [(0, 2), (1, 1), (2, 0)],  # 左下から右上
                ]
                left_col, left_row = winning_lines[self.winning_line_idx][0]
                self.slot_reels[left_col][left_row] = self.current_number
            
            # 中央と右のリールのみ回転
            for col in range(1, 3):
                self.slot_reels[col] = [self.slot_reels[col][2]] + self.slot_reels[col][:2]
                self.slot_reels[col][0] = random.randint(1, self.MAX_NUMBER)
            
            self.draw_slot_machine(spinning=True)
            self.root.after(60, lambda: self.animate_slot(step + 1))
        
        elif step < 36:  # 70から36に短縮（8ステップ）
            # 中央リール停止
            if step == 28:
                # 当選ラインに応じて中央リールを設定
                winning_lines = [
                    [(0, 0), (1, 0), (2, 0)],  # 上段横
                    [(0, 1), (1, 1), (2, 1)],  # 中段横
                    [(0, 2), (1, 2), (2, 2)],  # 下段横
                    [(0, 0), (1, 1), (2, 2)],  # 左上から右下
                    [(0, 2), (1, 1), (2, 0)],  # 左下から右上
                ]
                center_col, center_row = winning_lines[self.winning_line_idx][1]
                self.slot_reels[center_col][center_row] = self.current_number
            
            # 右リールのみ回転
            self.slot_reels[2] = [self.slot_reels[2][2]] + self.slot_reels[2][:2]
            self.slot_reels[2][0] = random.randint(1, self.MAX_NUMBER)
            
            self.draw_slot_machine(spinning=True)
            self.root.after(70, lambda: self.animate_slot(step + 1))
        
        elif step == 36:
            # 右リール停止
            # 当選ラインに応じて右リールを設定
            winning_lines = [
                [(0, 0), (1, 0), (2, 0)],  # 上段横
                [(0, 1), (1, 1), (2, 1)],  # 中段横
                [(0, 2), (1, 2), (2, 2)],  # 下段横
                [(0, 0), (1, 1), (2, 2)],  # 左上から右下
                [(0, 2), (1, 1), (2, 0)],  # 左下から右上
            ]
            right_col, right_row = winning_lines[self.winning_line_idx][2]
            self.slot_reels[right_col][right_row] = self.current_number
            
            self.draw_slot_machine(spinning=False)
            self.root.after(300, lambda: self.animate_slot(step + 1))
        
        elif step < 42:  # 点滅（5回）
            # 当たりラインをハイライト（点滅）
            # 点滅効果
            if (step - 37) % 2 == 0:
                self.draw_slot_machine(spinning=False, highlight_line=self.winning_line_idx)
            else:
                self.draw_slot_machine(spinning=False)
            
            self.root.after(200, lambda: self.animate_slot(step + 1))
        
        elif step == 42:
            # 点滅終了後、当選番号を表示してハイライトを点灯
            self.show_result()
            # ハイライトを点灯したまま描画
            self.draw_slot_machine(spinning=False, highlight_line=self.winning_line_idx)
        
        else:
            # ここには来ない（show_result()でアニメーション終了）
            pass
    
    def show_result(self):
        """結果表示"""
        self.used_numbers.add(self.current_number)
        
        # 番号表示を更新
        self.number_label.config(text=f"当選番号: {self.current_number}")
        
        # 履歴更新
        history_text = "、".join([str(n) for n in sorted(self.used_numbers)])
        self.history_label.config(text=history_text)
        
        # 残り数更新
        remaining = self.MAX_NUMBER - len(self.used_numbers)
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Frame):
                for child in widget.winfo_children():
                    if isinstance(child, tk.Label) and "抽選履歴" in child.cget("text"):
                        child.config(text=f"抽選履歴 (残り: {remaining}個)")
        
        self.is_animating = False
        self.draw_button.config(state=tk.NORMAL)
        
        # 初期状態に戻す
        self.draw_initial_state()
    
    def reset_lottery(self):
        """抽選をリセット"""
        if self.is_animating:
            return
        
        result = messagebox.askyesno("確認", "抽選履歴をリセットしますか？")
        if result:
            self.used_numbers.clear()
            self.current_number = None
            self.number_label.config(text="抽選ボタンを押してください")
            self.history_label.config(text="")
            
            # 残り数更新
            for widget in self.root.winfo_children():
                if isinstance(widget, tk.Frame):
                    for child in widget.winfo_children():
                        if isinstance(child, tk.Label) and "抽選履歴" in child.cget("text"):
                            child.config(text=f"抽選履歴 (残り: {self.MAX_NUMBER}個)")
            
            self.draw_initial_state()

def main():
    root = tk.Tk()
    app = BingoLottery(root)
    root.mainloop()

if __name__ == "__main__":
    main()

