import os
import threading
import shutil


class FileHandler:
    
    def __init__(self, storage_dir="shared_files"):
        self.storage_dir = storage_dir
        self.lock = threading.Lock()
        
        os.makedirs(self.storage_dir, exist_ok=True)
    
    def upload_file(self, filename, file_data):
        safe_filename = self._sanitize_filename(filename)
        
        with self.lock:
            try:
                filepath = os.path.join(self.storage_dir, safe_filename)
                
                with open(filepath, 'wb') as f:
                    f.write(file_data)
                
                return True, f"File '{safe_filename}' uploaded successfully"
            except Exception as e:
                return False, f"Error uploading file: {str(e)}"
    
    def download_file(self, filename):
        safe_filename = self._sanitize_filename(filename)
        
        with self.lock:
            try:
                filepath = os.path.join(self.storage_dir, safe_filename)
                
                if not os.path.exists(filepath):
                    return False, f"File '{safe_filename}' not found", 0
                
                if not os.path.isfile(filepath):
                    return False, f"'{safe_filename}' is not a file", 0
                
                filesize = os.path.getsize(filepath)
                
                with open(filepath, 'rb') as f:
                    file_data = f.read()
                
                return True, file_data, filesize
            except Exception as e:
                return False, f"Error downloading file: {str(e)}", 0
    
    def list_files(self):
        with self.lock:
            try:
                files = []
                for item in os.listdir(self.storage_dir):
                    filepath = os.path.join(self.storage_dir, item)
                    if os.path.isfile(filepath):
                        size = os.path.getsize(filepath)
                        files.append({
                            "name": item,
                            "size": size,
                            "size_human": self._human_readable_size(size)
                        })
                
                files.sort(key=lambda x: x["name"])
                
                return True, files
            except Exception as e:
                return False, f"Error listing files: {str(e)}"
    
    def _sanitize_filename(self, filename):
        filename = os.path.basename(filename)
        filename = filename.replace("..", "")
        return filename
    
    def _human_readable_size(self, size_bytes):
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
    
    def get_available_space(self):
        stat = shutil.disk_usage(self.storage_dir)
        return stat.free

