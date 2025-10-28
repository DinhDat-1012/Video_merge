import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import cv2
import numpy as np
import threading
import os
from datetime import datetime

class VideoMergerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sataja - Video Merger (2 Cameras - Aspect Ratio Preserved)")
        self.root.geometry("700x550")
        self.root.resizable(True, True)
        self.root.configure(bg="#f3e8ff")

        # Initialize variables
        self.videos_left = []
        self.videos_right = []
        self.output_path = None
        self.time_left = None
        self.time_right = None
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
            text="Sataja Video Merger - 2 Cameras\n(Aspect Ratio Preserved - FHD)",
            font=("Arial", 13, "bold"),
            bg="#f3e8ff",
            fg="#4c1d95"
        )
        title_label.pack(pady=(0, 10))

        # Grid for video selectors (1x2)
        grid_frame = tk.Frame(main_frame, bg="#f3e8ff")
        grid_frame.pack(fill=tk.BOTH, expand=True)

        # Configure grid weights for responsiveness
        grid_frame.columnconfigure(0, weight=1)
        grid_frame.columnconfigure(1, weight=1)
        grid_frame.rowconfigure(0, weight=1)

        # Create video selector panels
        self.create_video_selector_with_time(
            grid_frame, "Left Camera (Audio source)", "left"
        ).grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        
        self.create_video_selector_with_time(
            grid_frame, "Right Camera", "right"
        ).grid(row=0, column=1, padx=5, pady=5, sticky="nsew")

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
            height=6,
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
        if position == "left":
            self.left_listbox = listbox
            self.left_time_entry = time_entry
        elif position == "right":
            self.right_listbox = listbox
            self.right_time_entry = time_entry

        return frame

    def extract_time_from_filename(self, filename):
        """Extract time from filename in format: YYYYMMDD_HHMMSS or similar patterns"""
        import re
        basename = os.path.basename(filename)
        
        # Pattern 1: YYYYMMDD_HHMMSS (e.g., 20231025_143022.mp4)
        pattern1 = r'(\d{8})[-_](\d{6})'
        match = re.search(pattern1, basename)
        if match:
            date_str = match.group(1)
            time_str = match.group(2)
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
            title=f"Select {position.title()} Camera Videos",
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
                    if position == "left":
                        self.left_time_entry.delete(0, tk.END)
                        self.left_time_entry.insert(0, earliest_time)
                    elif position == "right":
                        self.right_time_entry.delete(0, tk.END)
                        self.right_time_entry.insert(0, earliest_time)
            
            for filename in sorted_files:
                listbox.insert(tk.END, os.path.basename(filename))
                if position == "left":
                    self.videos_left.append(filename)
                elif position == "right":
                    self.videos_right.append(filename)
    
    def clear_videos(self, position, listbox):
        listbox.delete(0, tk.END)
        if position == "left":
            self.videos_left = []
        elif position == "right":
            self.videos_right = []
    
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

    def resize_with_aspect_ratio(self, frame, target_width, target_height):
        """
        Resize frame to fit within target dimensions while preserving aspect ratio.
        Adds black bars (letterboxing/pillarboxing) if necessary.
        """
        if frame is None:
            return np.zeros((target_height, target_width, 3), dtype=np.uint8)
        
        h, w = frame.shape[:2]
        
        # Calculate aspect ratios
        frame_aspect = w / h
        target_aspect = target_width / target_height
        
        # Determine new dimensions
        if frame_aspect > target_aspect:
            # Frame is wider - fit to width, add top/bottom bars
            new_width = target_width
            new_height = int(target_width / frame_aspect)
        else:
            # Frame is taller - fit to height, add left/right bars
            new_height = target_height
            new_width = int(target_height * frame_aspect)
        
        # Resize frame
        resized = cv2.resize(frame, (new_width, new_height), interpolation=cv2.INTER_AREA)
        
        # Create black canvas
        canvas = np.zeros((target_height, target_width, 3), dtype=np.uint8)
        
        # Calculate position to center the frame
        y_offset = (target_height - new_height) // 2
        x_offset = (target_width - new_width) // 2
        
        # Place resized frame on canvas
        canvas[y_offset:y_offset+new_height, x_offset:x_offset+new_width] = resized
        
        return canvas

    def merge_videos(self):
        if self.is_processing:
            return
        
        # Check if at least 1 camera has video
        has_any_video = any([self.videos_left, self.videos_right])
        
        if not has_any_video:
            messagebox.showerror("Error", "Please select videos for at least one camera!")
            return
        
        if not self.output_path:
            messagebox.showerror("Error", "Please select an output directory!")
            return
        
        try:
            self.time_left = self.parse_time(self.left_time_entry.get()) if self.videos_left else 0
            self.time_right = self.parse_time(self.right_time_entry.get()) if self.videos_right else 0
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return
        
        self.is_processing = True
        self.merge_btn.config(state="disabled", text="Processing...")
        self.progress_label.config(text="Merging videos with time sync and aspect ratio preservation...")
        self.progress_bar.pack(pady=(5, 0))
        self.progress_bar['value'] = 0
        
        thread = threading.Thread(target=self.process_merge)
        thread.daemon = True
        thread.start()

    def get_video_info(self, video_path):
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        cap.release()
        if fps == 0 or fps is None:
            fps = 30
        return fps, frame_count, width, height
    
    def process_merge(self):
        try:
            # Get FPS and resolution info from cameras with video
            if self.videos_left:
                fps_left, _, width_left, height_left = self.get_video_info(self.videos_left[0])
            else:
                fps_left, width_left, height_left = 30, 1920, 1080
            
            if self.videos_right:
                fps_right, _, width_right, height_right = self.get_video_info(self.videos_right[0])
            else:
                fps_right, width_right, height_right = 30, 1920, 1080
            
            # Use FPS from first camera with video
            fps_output = fps_left if self.videos_left else fps_right
            
            # Calculate offset for each camera
            times = []
            if self.videos_left:
                times.append(self.time_left)
            if self.videos_right:
                times.append(self.time_right)
            
            latest_start = max(times) if times else 0
            
            offset_left = latest_start - self.time_left if self.videos_left else 0
            offset_right = latest_start - self.time_right if self.videos_right else 0
            
            # Create generators for cameras with video, None for cameras without
            gen_left = self.video_frame_generator(self.videos_left, fps_left, offset_left) if self.videos_left else None
            gen_right = self.video_frame_generator(self.videos_right, fps_right, offset_right) if self.videos_right else None
            
            # Output resolution: 1920x1080 (Full HD)
            out_width = 1920
            out_height = 1080
            cam_width = 960
            cam_height = 1080

            today_string = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file_name = "output_2cam_synced_aspect_preserved_" + today_string + ".mp4"
            output_file = os.path.join(self.output_path, output_file_name)
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_file, fourcc, fps_output, (out_width, out_height))
            
            # Calculate duration to estimate frames
            durations = []
            if self.videos_left:
                total_duration = sum([self.get_video_info(v)[1] / fps_left for v in self.videos_left])
                durations.append(total_duration - offset_left)
            if self.videos_right:
                total_duration = sum([self.get_video_info(v)[1] / fps_right for v in self.videos_right])
                durations.append(total_duration - offset_right)
            
            min_duration = max(durations) if durations else 0
            estimated_frames = int(min_duration * fps_output)
            
            frame_count = 0
            frame_ratio_right = fps_right / fps_output if self.videos_right else 1
            actual_frame_right = 0
            
            # Create black frame template
            black_frame = np.zeros((cam_height, cam_width, 3), dtype=np.uint8)
            
            # Get first frame from cameras with video
            frame_left = next(gen_left, None) if gen_left else None
            frame_right = next(gen_right, None) if gen_right else None
            
            while True:
                # Get frame from left or advance other cameras
                if gen_left:
                    frame_left = next(gen_left, None)
                
                # Sync right camera with left
                if gen_right:
                    target_frame_right = int(frame_count * frame_ratio_right)
                    while actual_frame_right < target_frame_right:
                        frame_right = next(gen_right, None)
                        actual_frame_right += 1
                        if frame_right is None:
                            break
                
                # Check if any camera still has frames
                has_any_frame = any([
                    frame_left is not None and gen_left is not None,
                    frame_right is not None and gen_right is not None
                ])
                
                if not has_any_frame:
                    break
                
                # Resize with aspect ratio preservation (letterboxing/pillarboxing)
                frame_l = self.resize_with_aspect_ratio(frame_left, cam_width, cam_height) if frame_left is not None else black_frame.copy()
                frame_r = self.resize_with_aspect_ratio(frame_right, cam_width, cam_height) if frame_right is not None else black_frame.copy()
                
                # Combine frames side by side
                final_frame = np.hstack((frame_l, frame_r))
                
                out.write(final_frame)
                frame_count += 1
                
                if estimated_frames > 0:
                    progress = min((frame_count / estimated_frames) * 100, 100)
                    self.root.after(0, lambda p=progress, f=frame_count: 
                                  self.update_progress(p, f, estimated_frames))
            
            out.release()
            
            # Create sync info
            cam_info = []
            if self.videos_left:
                cam_info.append(f"- Left Camera: {len(self.videos_left)} files, FPS: {fps_left:.2f}, Resolution: {width_left}x{height_left}")
            else:
                cam_info.append("- Left Camera: NO VIDEO (Black screen)")
            
            if self.videos_right:
                cam_info.append(f"- Right Camera: {len(self.videos_right)} files, FPS: {fps_right:.2f}, Resolution: {width_right}x{height_right}")
            else:
                cam_info.append("- Right Camera: NO VIDEO (Black screen)")
            
            sync_info = "Sync Info:\n" + "\n".join(cam_info) + \
                       f"\n- Output FPS: {fps_output:.2f}\n" \
                       f"- Output Resolution: 1920x1080 (Full HD)\n" \
                       f"- Aspect Ratio: PRESERVED (with letterboxing)\n" \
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