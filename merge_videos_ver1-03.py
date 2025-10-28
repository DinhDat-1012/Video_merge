import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import cv2
import numpy as np
import threading
import os
from datetime import datetime, timedelta

class VideoMergerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sataja - Video Merger")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        self.root.configure(bg="#f3e8ff")

        # Initialize variables
        self.videos_top_left = []
        self.videos_top_right = []
        self.videos_bottom_left = []
        self.videos_bottom_right = []
        self.output_path = None
        self.time_top_left = None
        self.time_top_right = None
        self.time_bottom_left = None
        self.time_bottom_right = None
        self.is_processing = False

        # Configure ttk style
        self.style = ttk.Style()
        self.style.configure("TButton", font=("Arial", 10, "bold"), padding=8)
        self.style.configure("TEntry", font=("Arial", 10))
        self.style.configure("TLabel", font=("Arial", 10, "bold"), background="#f3e8ff", foreground="#4c1d95")
        self.style.theme_use("clam")

        self.create_widgets()

    def create_widgets(self):
        # Main frame with padding
        main_frame = tk.Frame(self.root, bg="#f3e8ff", padx=15, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = tk.Label(
            main_frame,
            text="Sataja Video Merger - By Datdd9 (FHD version)",
            font=("Arial", 14, "bold"),
            bg="#f3e8ff",
            fg="#4c1d95"
        )
        title_label.pack(pady=(0, 10))

        # Grid for video selectors (2x2)
        grid_frame = tk.Frame(main_frame, bg="#f3e8ff")
        grid_frame.pack(fill=tk.BOTH, expand=True)

        # Configure grid weights for responsiveness
        grid_frame.columnconfigure(0, weight=1)
        grid_frame.columnconfigure(1, weight=1)
        grid_frame.rowconfigure(0, weight=1)
        grid_frame.rowconfigure(1, weight=1)

        # Create video selector panels with reduced spacing
        self.create_video_selector_with_time(
            grid_frame, "Top Left Camera (Optional)", "top_left"
        ).grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        self.create_video_selector_with_time(
            grid_frame, "Top Right Camera - MHU (Optional - Audio source)", "top_right"
        ).grid(row=0, column=1, padx=5, pady=5, sticky="nsew")
        self.create_video_selector_with_time(
            grid_frame, "Bottom Left Camera (Optional)", "bottom_left"
        ).grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        self.create_video_selector_with_time(
            grid_frame, "Bottom Right Camera (Optional)", "bottom_right"
        ).grid(row=1, column=1, padx=5, pady=5, sticky="nsew")

        # Output path section
        output_frame = tk.Frame(main_frame, bg="#f3e8ff")
        output_frame.pack(fill=tk.X, pady=(10, 5))

        output_label = ttk.Label(
            output_frame,
            text="📁 Output Directory:"
        )
        output_label.pack(anchor=tk.W, pady=(0, 5))

        output_inner_frame = tk.Frame(output_frame, bg="#f3e8ff")
        output_inner_frame.pack(fill=tk.X)

        self.output_entry = ttk.Entry(output_inner_frame)
        self.output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        output_btn = ttk.Button(
            output_inner_frame,
            text="Select Folder",
            command=self.select_output_path
        )
        output_btn.pack(side=tk.RIGHT)

        # Progress section
        self.progress_frame = tk.Frame(main_frame, bg="#f3e8ff")
        self.progress_frame.pack(fill=tk.X, pady=(5, 5))

        self.progress_label = ttk.Label(
            self.progress_frame,
            text=""
        )
        self.progress_label.pack()

        self.progress_bar = ttk.Progressbar(
            self.progress_frame,
            mode='determinate',
            length=400
        )

        # Merge button
        button_frame = tk.Frame(main_frame, bg="#f3e8ff")
        button_frame.pack(fill=tk.X, pady=(5, 0))

        self.merge_btn = ttk.Button(
            button_frame,
            text="Merge Videos",
            command=self.merge_videos,
            style="Accent.TButton"
        )
        self.merge_btn.pack(fill=tk.X)

        # Configure accent button style
        self.style.configure("Accent.TButton", background="#6b21a8", foreground="white")

    def create_video_selector_with_time(self, parent, label_text, position):
        frame = tk.Frame(parent, bg="#ffffff", relief=tk.RAISED, bd=1, padx=8, pady=8)
        frame.grid_propagate(False)

        # Title
        label = ttk.Label(frame, text=label_text)
        label.pack(anchor=tk.W, pady=(0, 5))

        # Video selection
        video_frame = tk.Frame(frame, bg="#ffffff")
        video_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))

        listbox_frame = tk.Frame(video_frame, bg="#ffffff", relief=tk.SUNKEN, bd=1)
        listbox_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(listbox_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        listbox = tk.Listbox(
            listbox_frame,
            font=("Arial", 9),
            height=4,
            yscrollcommand=scrollbar.set,
            activestyle="none",
            relief=tk.FLAT
        )
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)

        # Buttons
        btn_frame = tk.Frame(video_frame, bg="#ffffff")
        btn_frame.pack(side=tk.RIGHT, padx=(5, 0))

        add_btn = ttk.Button(
            btn_frame,
            text="Add Videos",
            command=lambda: self.select_videos(position, listbox)
        )
        add_btn.pack(pady=(0, 5))

        clear_btn = ttk.Button(
            btn_frame,
            text="Clear All",
            command=lambda: self.clear_videos(position, listbox)
        )
        clear_btn.pack()

        # Time input
        time_frame = tk.Frame(frame, bg="#ffffff")
        time_frame.pack(fill=tk.X)

        time_label = ttk.Label(
            time_frame,
            text="Start Time (HH:MM:SS):"
        )
        time_label.pack(side=tk.LEFT, padx=(0, 5))

        time_entry = ttk.Entry(
            time_frame,
            width=12
        )
        time_entry.pack(side=tk.LEFT)
        time_entry.insert(0, "00:00:00")

        # Store references
        if position == "top_left":
            self.top_left_listbox = listbox
            self.top_left_time_entry = time_entry
        elif position == "top_right":
            self.top_right_listbox = listbox
            self.top_right_time_entry = time_entry
        elif position == "bottom_left":
            self.bottom_left_listbox = listbox
            self.bottom_left_time_entry = time_entry
        elif position == "bottom_right":
            self.bottom_right_listbox = listbox
            self.bottom_right_time_entry = time_entry

        return frame

    def extract_time_from_filename(self, filename):
        """Extract time from filename in format: YYYYMMDD_HHMMSS or similar patterns"""
        import re
        basename = os.path.basename(filename)
        
        # Pattern 1: YYYYMMDD_HHMMSS (e.g., 20231025_143022.mp4)
        pattern1 = r'(\d{8})[-_](\d{6})'
        match = re.search(pattern1, basename)
        if match:
            date_str = match.group(1)  # YYYYMMDD
            time_str = match.group(2)  # HHMMSS
            try:
                hour = int(time_str[0:2])
                minute = int(time_str[2:4])
                second = int(time_str[4:6])
                return f"{hour:02d}:{minute:02d}:{second:02d}"
            except:
                pass
        
        # Pattern 2: HH-MM-SS or HH_MM_SS (e.g., 14-30-22.mp4)
        pattern2 = r'(\d{2})[-_](\d{2})[-_](\d{2})'
        match = re.search(pattern2, basename)
        if match:
            try:
                hour = int(match.group(1))
                minute = int(match.group(2))
                second = int(match.group(3))
                if hour < 24 and minute < 60 and second < 60:
                    return f"{hour:02d}:{minute:02d}:{second:02d}"
            except:
                pass
        
        # Pattern 3: HHMMSS (e.g., 143022.mp4)
        pattern3 = r'(\d{6})'
        matches = re.findall(pattern3, basename)
        for time_str in matches:
            try:
                hour = int(time_str[0:2])
                minute = int(time_str[2:4])
                second = int(time_str[4:6])
                if hour < 24 and minute < 60 and second < 60:
                    return f"{hour:02d}:{minute:02d}:{second:02d}"
            except:
                pass
        
        return None

    def select_videos(self, position, listbox):
        filenames = filedialog.askopenfilenames(
            title=f"Select {position.replace('_', ' ').title()} Videos",
            filetypes=[
                ("Video files", "*.mp4 *.avi *.mov *.mkv *.flv *.wmv"),
                ("All files", "*.*")
            ]
        )
        
        if filenames:
            sorted_files = sorted(filenames)
            
            # Extract time from the first (earliest) file
            if sorted_files:
                earliest_time = self.extract_time_from_filename(sorted_files[0])
                if earliest_time:
                    # Update the corresponding time entry
                    if position == "top_left":
                        self.top_left_time_entry.delete(0, tk.END)
                        self.top_left_time_entry.insert(0, earliest_time)
                    elif position == "top_right":
                        self.top_right_time_entry.delete(0, tk.END)
                        self.top_right_time_entry.insert(0, earliest_time)
                    elif position == "bottom_left":
                        self.bottom_left_time_entry.delete(0, tk.END)
                        self.bottom_left_time_entry.insert(0, earliest_time)
                    elif position == "bottom_right":
                        self.bottom_right_time_entry.delete(0, tk.END)
                        self.bottom_right_time_entry.insert(0, earliest_time)
            
            for filename in sorted_files:
                listbox.insert(tk.END, os.path.basename(filename))
                if position == "top_left":
                    self.videos_top_left.append(filename)
                elif position == "top_right":
                    self.videos_top_right.append(filename)
                elif position == "bottom_left":
                    self.videos_bottom_left.append(filename)
                elif position == "bottom_right":
                    self.videos_bottom_right.append(filename)
    
    def clear_videos(self, position, listbox):
        listbox.delete(0, tk.END)
        if position == "top_left":
            self.videos_top_left = []
        elif position == "top_right":
            self.videos_top_right = []
        elif position == "bottom_left":
            self.videos_bottom_left = []
        elif position == "bottom_right":
            self.videos_bottom_right = []
    
    def select_output_path(self):
        directory = filedialog.askdirectory(title="Select Output Directory")
        if directory:
            self.output_path = directory
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, directory)
    
    def parse_time(self, time_str):
        """Convert HH:MM:SS to seconds with strict validation"""
        try:
            parts = time_str.strip().split(':')
            if len(parts) != 3:
                raise ValueError("Time format must be HH:MM:SS")
            
            hours = int(parts[0])
            minutes = int(parts[1])
            seconds = int(parts[2])
            
            if hours < 0 or minutes < 0 or seconds < 0:
                raise ValueError("Time cannot be negative")
            if minutes >= 60 or seconds >= 60:
                raise ValueError("Minutes and seconds must be less than 60")
            if hours > 99:
                raise ValueError("Hours must be less than 100")
            
            return hours * 3600 + minutes * 60 + seconds
        except ValueError as e:
            raise ValueError(f"Invalid time: {time_str}. Use HH:MM:SS format\n({str(e)})")

    def merge_videos(self):
        if self.is_processing:
            return
        
        # Kiểm tra xem có ít nhất 1 camera có video không
        has_any_video = any([
            self.videos_top_left, 
            self.videos_top_right, 
            self.videos_bottom_left, 
            self.videos_bottom_right
        ])
        
        if not has_any_video:
            messagebox.showerror("Error", "Please select videos for at least one camera position!")
            return
        
        if not self.output_path:
            messagebox.showerror("Error", "Please select an output directory!")
            return
        
        # Hiển thị cảnh báo nếu thiếu camera
        missing_cams = []
        if not self.videos_top_left:
            missing_cams.append("Top Left")
        if not self.videos_top_right:
            missing_cams.append("Top Right (MHU)")
        if not self.videos_bottom_left:
            missing_cams.append("Bottom Left")
        if not self.videos_bottom_right:
            missing_cams.append("Bottom Right")
        
        if missing_cams:
            msg = f"Warning: The following cameras have no videos and will show black screen:\n\n"
            msg += "\n".join(f"• {cam}" for cam in missing_cams)
            msg += "\n\nDo you want to continue?"
            
            if not messagebox.askyesno("Missing Cameras", msg):
                return
        
        try:
            self.time_top_left = self.parse_time(self.top_left_time_entry.get()) if self.videos_top_left else 0
            self.time_top_right = self.parse_time(self.top_right_time_entry.get()) if self.videos_top_right else 0
            self.time_bottom_left = self.parse_time(self.bottom_left_time_entry.get()) if self.videos_bottom_left else 0
            self.time_bottom_right = self.parse_time(self.bottom_right_time_entry.get()) if self.videos_bottom_right else 0
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return
        
        self.is_processing = True
        self.merge_btn.config(state="disabled", text="Processing...")
        self.progress_label.config(text="Merging videos with time sync...")
        self.progress_bar.pack(pady=(5, 0))
        self.progress_bar['value'] = 0
        
        thread = threading.Thread(target=self.process_merge)
        thread.daemon = True
        thread.start()

    def get_video_info(self, video_path):
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.release()
        if fps == 0 or fps is None:
            fps = 30
        return fps, frame_count
    
    def process_merge(self):
        try:
            import subprocess
            import tempfile
            
            # Lấy thông tin FPS từ các camera có video
            fps_top_left = self.get_video_info(self.videos_top_left[0])[0] if self.videos_top_left else 30
            fps_top_right = self.get_video_info(self.videos_top_right[0])[0] if self.videos_top_right else 30
            fps_bottom_left = self.get_video_info(self.videos_bottom_left[0])[0] if self.videos_bottom_left else 30
            fps_bottom_right = self.get_video_info(self.videos_bottom_right[0])[0] if self.videos_bottom_right else 30
            
            # Sử dụng FPS của camera đầu tiên có video
            fps_output = fps_top_left if self.videos_top_left else (
                fps_top_right if self.videos_top_right else (
                    fps_bottom_left if self.videos_bottom_left else fps_bottom_right
                )
            )
            
            # Tính toán offset cho từng camera
            times = []
            if self.videos_top_left:
                times.append(self.time_top_left)
            if self.videos_top_right:
                times.append(self.time_top_right)
            if self.videos_bottom_left:
                times.append(self.time_bottom_left)
            if self.videos_bottom_right:
                times.append(self.time_bottom_right)
            
            latest_start = max(times) if times else 0
            
            offset_top_left = latest_start - self.time_top_left if self.videos_top_left else 0
            offset_top_right = latest_start - self.time_top_right if self.videos_top_right else 0
            offset_bottom_left = latest_start - self.time_bottom_left if self.videos_bottom_left else 0
            offset_bottom_right = latest_start - self.time_bottom_right if self.videos_bottom_right else 0
            
            # Tạo generators cho các camera có video, None cho camera không có video
            gen_top_left = self.video_frame_generator(self.videos_top_left, fps_top_left, offset_top_left) if self.videos_top_left else None
            gen_top_right = self.video_frame_generator(self.videos_top_right, fps_top_right, offset_top_right) if self.videos_top_right else None
            gen_bottom_left = self.video_frame_generator(self.videos_bottom_left, fps_bottom_left, offset_bottom_left) if self.videos_bottom_left else None
            gen_bottom_right = self.video_frame_generator(self.videos_bottom_right, fps_bottom_right, offset_bottom_right) if self.videos_bottom_right else None
            
            # Output resolution: 1920x1080 (Full HD)
            out_width = 1920
            out_height = 1080
            cam_width = 960
            cam_height = 540

            today_string = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file_name = "output_4cam_synced_1080p_" + today_string + ".mp4"
            
            # Tạo file tạm không có audio
            temp_output_file = os.path.join(self.output_path, "temp_" + output_file_name)
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(temp_output_file, fourcc, fps_output, (out_width, out_height))
            
            # Tính toán duration để estimate frames
            durations = []
            if self.videos_top_left:
                total_duration = sum([self.get_video_info(v)[1] / fps_top_left for v in self.videos_top_left])
                durations.append(total_duration - offset_top_left)
            if self.videos_top_right:
                total_duration = sum([self.get_video_info(v)[1] / fps_top_right for v in self.videos_top_right])
                durations.append(total_duration - offset_top_right)
            if self.videos_bottom_left:
                total_duration = sum([self.get_video_info(v)[1] / fps_bottom_left for v in self.videos_bottom_left])
                durations.append(total_duration - offset_bottom_left)
            if self.videos_bottom_right:
                total_duration = sum([self.get_video_info(v)[1] / fps_bottom_right for v in self.videos_bottom_right])
                durations.append(total_duration - offset_bottom_right)
            
            min_duration = max(durations) if durations else 0
            estimated_frames = int(min_duration * fps_output)
            
            frame_count = 0
            frame_ratio_top_right = fps_top_right / fps_output if self.videos_top_right else 1
            frame_ratio_bottom_left = fps_bottom_left / fps_output if self.videos_bottom_left else 1
            frame_ratio_bottom_right = fps_bottom_right / fps_output if self.videos_bottom_right else 1
            
            actual_frame_top_right = 0
            actual_frame_bottom_left = 0
            actual_frame_bottom_right = 0
            
            # Tạo black frame mẫu
            black_frame = np.zeros((cam_height, cam_width, 3), dtype=np.uint8)
            
            # Lấy frame đầu tiên từ các camera có video
            frame_top_left = next(gen_top_left, None) if gen_top_left else None
            frame_top_right = next(gen_top_right, None) if gen_top_right else None
            frame_bottom_left = next(gen_bottom_left, None) if gen_bottom_left else None
            frame_bottom_right = next(gen_bottom_right, None) if gen_bottom_right else None
            
            while True:
                # Lấy frame từ top_left hoặc advance các camera khác
                if gen_top_left:
                    frame_top_left = next(gen_top_left, None)
                
                # Sync các camera khác với top_left
                if gen_top_right:
                    target_frame_top_right = int(frame_count * frame_ratio_top_right)
                    while actual_frame_top_right < target_frame_top_right:
                        frame_top_right = next(gen_top_right, None)
                        actual_frame_top_right += 1
                        if frame_top_right is None:
                            break
                
                if gen_bottom_left:
                    target_frame_bottom_left = int(frame_count * frame_ratio_bottom_left)
                    while actual_frame_bottom_left < target_frame_bottom_left:
                        frame_bottom_left = next(gen_bottom_left, None)
                        actual_frame_bottom_left += 1
                        if frame_bottom_left is None:
                            break
                
                if gen_bottom_right:
                    target_frame_bottom_right = int(frame_count * frame_ratio_bottom_right)
                    while actual_frame_bottom_right < target_frame_bottom_right:
                        frame_bottom_right = next(gen_bottom_right, None)
                        actual_frame_bottom_right += 1
                        if frame_bottom_right is None:
                            break
                
                # Kiểm tra xem có camera nào còn frame không
                has_any_frame = any([
                    frame_top_left is not None and gen_top_left is not None,
                    frame_top_right is not None and gen_top_right is not None,
                    frame_bottom_left is not None and gen_bottom_left is not None,
                    frame_bottom_right is not None and gen_bottom_right is not None
                ])
                
                if not has_any_frame:
                    break
                
                # Sử dụng frame hoặc black frame cho mỗi vị trí
                frame_tl = cv2.resize(frame_top_left, (cam_width, cam_height)) if frame_top_left is not None else black_frame.copy()
                frame_tr = cv2.resize(frame_top_right, (cam_width, cam_height)) if frame_top_right is not None else black_frame.copy()
                frame_bl = cv2.resize(frame_bottom_left, (cam_width, cam_height)) if frame_bottom_left is not None else black_frame.copy()
                frame_br = cv2.resize(frame_bottom_right, (cam_width, cam_height)) if frame_bottom_right is not None else black_frame.copy()
                
                # Combine frames into 2x2 grid
                top_row = np.hstack((frame_tl, frame_tr))
                bottom_row = np.hstack((frame_bl, frame_br))
                final_frame = np.vstack((top_row, bottom_row))
                
                out.write(final_frame)
                frame_count += 1
                
                if estimated_frames > 0:
                    progress = min((frame_count / estimated_frames) * 100, 100)
                    self.root.after(0, lambda p=progress, f=frame_count: 
                                  self.update_progress(p, f, estimated_frames))
            
            out.release()
            
            # Tính toán thời gian bắt đầu và kết thúc của output video
            # Output bắt đầu từ latest_start (thời gian muộn nhất trong các camera)
            output_start_time = latest_start
            output_end_time = latest_start + min_duration
            
            # Xử lý audio từ MHU (Top Right)
            output_file = os.path.join(self.output_path, output_file_name)
            
            if self.videos_top_right:
                try:
                    # Tạo file list cho ffmpeg concat
                    audio_list_file = os.path.join(self.output_path, "audio_list.txt")
                    with open(audio_list_file, 'w') as f:
                        for video in self.videos_top_right:
                            # Escape single quotes trong path
                            escaped_path = video.replace("'", "'\\''")
                            f.write(f"file '{escaped_path}'\n")
                    
                    # Extract và concat toàn bộ audio từ các video MHU trước
                    temp_full_audio_file = os.path.join(self.output_path, "temp_full_audio.aac")
                    
                    ffmpeg_concat_cmd = [
                        'ffmpeg', '-y',
                        '-f', 'concat',
                        '-safe', '0',
                        '-i', audio_list_file,
                        '-vn',  # No video
                        '-acodec', 'aac',
                        '-b:a', '192k',
                        temp_full_audio_file
                    ]
                    
                    subprocess.run(ffmpeg_concat_cmd, check=True, 
                                 stdout=subprocess.DEVNULL, 
                                 stderr=subprocess.DEVNULL)
                    
                    # Tính toán offset audio dựa trên thời gian bắt đầu của MHU và output
                    # MHU bắt đầu từ self.time_top_right
                    # Output bắt đầu từ output_start_time
                    # Nên cần skip audio từ vị trí: output_start_time - self.time_top_right
                    audio_start_offset = output_start_time - self.time_top_right
                    
                    # Cắt audio từ vị trí audio_start_offset với duration = min_duration
                    temp_audio_file = os.path.join(self.output_path, "temp_audio.aac")
                    
                    ffmpeg_cut_cmd = [
                        'ffmpeg', '-y',
                        '-i', temp_full_audio_file,
                        '-ss', str(audio_start_offset),  # Bắt đầu từ thời điểm này
                        '-t', str(min_duration),          # Lấy đúng duration
                        '-acodec', 'copy',                # Copy codec để nhanh
                        temp_audio_file
                    ]
                    
                    subprocess.run(ffmpeg_cut_cmd, check=True,
                                 stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL)
                    
                    # Merge video (temp) với audio đã cắt
                    ffmpeg_merge_cmd = [
                        'ffmpeg', '-y',
                        '-i', temp_output_file,
                        '-i', temp_audio_file,
                        '-c:v', 'copy',
                        '-c:a', 'aac',
                        '-shortest',
                        output_file
                    ]
                    
                    subprocess.run(ffmpeg_merge_cmd, check=True,
                                 stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL)
                    
                    # Xóa các file tạm
                    try:
                        os.remove(temp_output_file)
                        os.remove(temp_full_audio_file)
                        os.remove(temp_audio_file)
                        os.remove(audio_list_file)
                    except:
                        pass
                    
                    # Format thời gian cho thông báo
                    def seconds_to_time(secs):
                        h = int(secs // 3600)
                        m = int((secs % 3600) // 60)
                        s = int(secs % 60)
                        return f"{h:02d}:{m:02d}:{s:02d}"
                    
                    audio_info = f"Audio: Added from Top Right (MHU) camera\n"
                    audio_info += f"  - Audio start: {seconds_to_time(output_start_time)}\n"
                    audio_info += f"  - Audio end: {seconds_to_time(output_end_time)}\n"
                    audio_info += f"  - Audio duration: {min_duration:.2f}s"
                    
                except Exception as e:
                    # Nếu lỗi audio, chỉ copy video file
                    try:
                        os.rename(temp_output_file, output_file)
                    except:
                        import shutil
                        shutil.move(temp_output_file, output_file)
                    audio_info = f"Audio: Failed to add ({str(e)})"
            else:
                # Không có MHU video, chỉ rename temp file
                try:
                    os.rename(temp_output_file, output_file)
                except:
                    import shutil
                    shutil.move(temp_output_file, output_file)
                audio_info = "Audio: No audio (MHU camera not selected)"
            
            # Tạo thông tin sync
            cam_info = []
            if self.videos_top_left:
                cam_info.append(f"- Top Left: {len(self.videos_top_left)} files, FPS: {fps_top_left:.2f}")
            else:
                cam_info.append("- Top Left: NO VIDEO (Black screen)")
            
            if self.videos_top_right:
                cam_info.append(f"- Top Right (MHU): {len(self.videos_top_right)} files, FPS: {fps_top_right:.2f}")
            else:
                cam_info.append("- Top Right (MHU): NO VIDEO (Black screen)")
            
            if self.videos_bottom_left:
                cam_info.append(f"- Bottom Left: {len(self.videos_bottom_left)} files, FPS: {fps_bottom_left:.2f}")
            else:
                cam_info.append("- Bottom Left: NO VIDEO (Black screen)")
            
            if self.videos_bottom_right:
                cam_info.append(f"- Bottom Right: {len(self.videos_bottom_right)} files, FPS: {fps_bottom_right:.2f}")
            else:
                cam_info.append("- Bottom Right: NO VIDEO (Black screen)")
            
            sync_info = "Sync Info:\n" + "\n".join(cam_info) + \
                       f"\n- Output FPS: {fps_output:.2f}\n" \
                       f"- Output Resolution: 1920x1080 (Full HD)\n" \
                       f"- {audio_info}\n" \
                       f"Total {frame_count} frames processed"
            
            self.root.after(0, lambda: self.merge_complete(output_file, sync_info))
            
        except Exception as e:
            self.root.after(0, lambda: self.merge_error(str(e)))
    
    def video_frame_generator(self, video_list, fps, offset_seconds):
        skip_frames = int(offset_seconds * fps)
        frames_skipped = 0
        
        for video_path in video_list:
            cap = cv2.VideoCapture(video_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            if frames_skipped < skip_frames:
                frames_to_skip = min(skip_frames - frames_skipped, total_frames)
                cap.set(cv2.CAP_PROP_POS_FRAMES, frames_to_skip)
                frames_skipped += frames_to_skip
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                    
                if frames_skipped >= skip_frames:
                    yield frame
                else:
                    frames_skipped += 1
            
            cap.release()
    
    def update_progress(self, value, current, total):
        self.progress_bar['value'] = value
        self.progress_label.config(text=f"Processing: {int(value)}% ({current}/{total} frames)")
    
    def merge_complete(self, output_file, sync_info):
        self.is_processing = False
        self.progress_bar.pack_forget()
        self.progress_label.config(text="")
        self.merge_btn.config(state="normal", text="Merge Videos with Time Sync")
        
        messagebox.showinfo(
            "Success",
            f"Videos merged successfully!\n\n{sync_info}\n\nOutput: {output_file}"
        )
    
    def merge_error(self, error_message):
        self.is_processing = False
        self.progress_bar.pack_forget()
        self.progress_label.config(text="")
        self.merge_btn.config(state="normal", text="Merge Videos with Time Sync")
        
        messagebox.showerror("Error", f"An error occurred:\n\n{error_message}")

def main():
    root = tk.Tk()
    app = VideoMergerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()